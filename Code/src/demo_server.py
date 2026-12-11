"""Serve the local upload demo with controlled Model 1 score maps."""

import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO

import numpy as np
import yaml
from PIL import Image, ImageOps

from src.data.preprocessing import RGBTransform, ResizeGeometry
from src.utils import DEFAULT_CONFIG_PATH


def controlled_scores(image: np.ndarray, geometry: ResizeGeometry, response: str) -> np.ndarray:
    """Place a known rectangle on the model grid for the flagged demo."""
    scores = np.zeros(image.shape[1:], np.float32)
    if response == "flagged":
        content = scores[geometry.content]
        x = round(geometry.width * 0.2)
        y = round(geometry.height * 0.25)
        content[y:max(y + 1, round(geometry.height * 0.5)),
                x:max(x + 1, round(geometry.width * 0.5))] = 1
    return scores


class DemoHandler(SimpleHTTPRequestHandler):
    transform: RGBTransform

    def do_POST(self) -> None:
        # The local demo accepts the original encoded upload without saving it.
        if self.path not in ("/predict/flagged", "/predict/empty", "/predict/failure"):
            self.send_error(404)
            return
        if self.path == "/predict/failure":
            self.send_error(503, "Simulated inference failure")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 32 * 1024 * 1024:
                self.send_error(413)
                return
            with Image.open(BytesIO(self.rfile.read(length)), formats=["JPEG", "PNG"]) as photo:
                if photo.mode not in ("RGB", "RGBA", "P", "CMYK", "YCbCr"):
                    raise ValueError("Expected a colour photo.")
                rgb = np.array(ImageOps.exif_transpose(photo).convert("RGB"))
            image, geometry = self.transform.image(rgb)
            scores = controlled_scores(image, geometry, self.path.rsplit("/", 1)[1])
            restored = geometry.restore(scores)
            bounds = Image.fromarray(restored >= 0.5).getbbox()
        except (ValueError, OSError, Image.DecompressionBombError):
            self.send_error(400, "Invalid colour photo")
            return

        # The controlled predictor emits at most one connected rectangle.
        boxes = []
        if bounds:
            left, top, right, bottom = bounds
            boxes.append(dict(x=left, y=top, width=right-left, height=bottom-top))
        body = json.dumps(boxes).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def create_server(port: int = 8000) -> ThreadingHTTPServer:
    config = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    DemoHandler.transform = RGBTransform.from_config()
    handler = partial(DemoHandler, directory=config["frontend"]["root_dir"])
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


if __name__ == "__main__":
    with create_server() as server:
        print(f"Open http://127.0.0.1:{server.server_port}")
        server.serve_forever()
