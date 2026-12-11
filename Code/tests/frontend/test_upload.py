import struct
import unittest
import zlib
from io import BytesIO
from threading import Thread
from typing import ClassVar
from unittest.mock import patch

import numpy as np
from PIL import Image
from src.data.augmentation import TrainingView
from src.data.preprocessing import RGBTransform
from src.demo_server import controlled_scores, create_server
from playwright.sync_api import Browser, expect, sync_playwright


def png(width: int, height: int, grayscale: bool = False) -> bytes:
    """Build a synthetic photo with known source dimensions and color type."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    color_type = 0 if grayscale else 2
    pixel = b"\x48" if grayscale else b"\x48\x69\x8a"
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    row = b"\x00" + pixel * width
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b"")


class UploadBrowserTests(unittest.TestCase):
    url: ClassVar[str]
    browser: ClassVar[Browser]

    @classmethod
    def setUpClass(cls) -> None:
        server = create_server(port=0)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(server.shutdown)
        cls.url = f"http://127.0.0.1:{server.server_port}"

        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = playwright.chromium.launch(channel="chrome")
        cls.addClassCleanup(cls.browser.close)

    def setUp(self) -> None:
        self.page = self.browser.new_page(viewport={"width": 1100, "height": 900})
        self.addCleanup(self.page.close)
        self.page.goto(self.url)

    def upload_photo(self) -> None:
        self.page.get_by_label("Whole-cervix RGB photo").set_input_files(
            {"name": "photo.png", "mimeType": "image/png", "buffer": png(400, 200)}
        )

    def test_flagged_region_stays_aligned_when_preview_resizes(self) -> None:
        self.upload_photo()
        self.page.get_by_role("button", name="Run demo").click()

        photo = self.page.get_by_role("img", name="Uploaded cervix photo")
        box = self.page.get_by_role("img", name="Flagged region 1")
        expect(box.get_by_text("Probability unavailable", exact=True)).to_be_visible()

        previous_width = float("inf")
        for width in (1100, 390):
            self.page.set_viewport_size({"width": width, "height": 900})
            self.page.evaluate("() => new Promise(requestAnimationFrame)")
            image_bounds = photo.bounding_box()
            box_bounds = box.bounding_box()
            assert image_bounds is not None and box_bounds is not None
            self.assertLess(image_bounds["width"], previous_width)
            previous_width = image_bounds["width"]

            # The controlled box covers source pixels x=80..200 and y=50..100.
            scale = image_bounds["width"] / 400
            self.assertAlmostEqual(box_bounds["x"] - image_bounds["x"], 80 * scale, delta=1)
            self.assertAlmostEqual(box_bounds["y"] - image_bounds["y"], 50 * scale, delta=1)
            self.assertAlmostEqual(box_bounds["width"], 120 * scale, delta=1)
            self.assertAlmostEqual(box_bounds["height"], 50 * scale, delta=1)

    def test_missing_photo_has_actionable_feedback(self) -> None:
        self.page.get_by_role("button", name="Run demo").click()
        expect(self.page.get_by_role("alert")).to_have_text("Choose a JPEG or PNG photo to continue.")
        expect(self.page.get_by_label("Whole-cervix RGB photo")).to_be_focused()

    def test_uploaded_png_reaches_predictor_with_training_pixels(self) -> None:
        rgb = np.full((200, 400, 3), [0x48, 0x69, 0x8a], np.uint8)
        mask = np.ones(rgb.shape[:2], bool)
        expected = RGBTransform.from_config().training_view(TrainingView("fixture", 0, rgb, mask, mask))
        with patch("src.demo_server.controlled_scores", wraps=controlled_scores) as predictor:
            self.upload_photo()
            self.page.get_by_role("button", name="Run demo").click()
            expect(self.page.get_by_role("img", name="Flagged region 1")).to_be_visible()
            np.testing.assert_array_equal(predictor.call_args.args[0], expected.tensor)

    def test_corrupt_or_mislabeled_photo_is_rejected(self) -> None:
        for content in (b"not a photo", b"\x89PNG\r\n\x1a\ntruncated"):
            with self.subTest(content=content):
                self.page.get_by_label("Whole-cervix RGB photo").set_input_files(
                    {"name": "corrupt.png", "mimeType": "image/png", "buffer": content}
                )
                self.page.get_by_role("button", name="Run demo").click()
                expect(self.page.get_by_role("alert")).to_contain_text("Choose a valid color JPEG or PNG")
                expect(self.page.get_by_role("img", name="Uploaded cervix photo")).to_have_count(0)

    def test_transparent_upload_uses_white_preview_background(self) -> None:
        pixels = np.zeros((4, 4, 4), np.uint8)
        pixels[:, :, 0] = 255
        pixels[:, 2:, 3] = 255
        encoded = BytesIO()
        Image.fromarray(pixels).save(encoded, format="PNG")
        expected = np.full((4, 4, 3), 255, np.uint8)
        expected[:, 2:, 1:] = 0
        with patch("src.demo_server.controlled_scores", wraps=controlled_scores) as predictor:
            self.page.get_by_label("Whole-cervix RGB photo").set_input_files(
                {"name": "alpha.png", "mimeType": "image/png", "buffer": encoded.getvalue()}
            )
            self.page.get_by_role("button", name="Run demo").click()
            expect(self.page.get_by_role("img", name="Flagged region 1")).to_be_visible()
            tensor, _ = RGBTransform.from_config().image(expected)
            np.testing.assert_array_equal(predictor.call_args.args[0], tensor)

    def test_size_rejection_explains_how_to_recover(self) -> None:
        self.page.route("**/predict/flagged", lambda route: route.fulfill(status=413))
        self.upload_photo()
        self.page.get_by_role("button", name="Run demo").click()
        expect(self.page.get_by_role("alert")).to_have_text("Choose a photo no larger than 32 MiB.")

    def test_valid_grayscale_png_is_rejected(self) -> None:
        self.page.get_by_label("Whole-cervix RGB photo").set_input_files(
            {"name": "gray.png", "mimeType": "image/png", "buffer": png(400, 200, grayscale=True)}
        )
        self.page.get_by_role("button", name="Run demo").click()
        expect(self.page.get_by_role("alert")).to_contain_text("valid color JPEG or PNG")
        expect(self.page.get_by_role("img", name="Uploaded cervix photo")).to_have_count(0)

    def test_decodes_a_color_jpeg(self) -> None:
        encoded = self.page.evaluate("""() => {
          const canvas = document.createElement("canvas");
          const context = canvas.getContext("2d");
          context.fillStyle = "#48698a";
          context.fillRect(0, 0, canvas.width, canvas.height);
          return Array.from(atob(canvas.toDataURL("image/jpeg").split(",")[1]), byte => byte.charCodeAt(0));
        }""")
        self.page.get_by_label("Whole-cervix RGB photo").set_input_files(
            {"name": "photo.jpg", "mimeType": "image/jpeg", "buffer": bytes(encoded)}
        )
        self.page.get_by_role("button", name="Run demo").click()
        expect(self.page.get_by_role("img", name="Uploaded cervix photo")).to_be_visible()
        expect(self.page.get_by_role("img", name="Flagged region 1")).to_be_visible()

    def test_empty_result_keeps_photo_and_clears_previous_box(self) -> None:
        self.upload_photo()
        run = self.page.get_by_role("button", name="Run demo")
        run.click()
        box = self.page.get_by_role("img", name="Flagged region 1")
        expect(box).to_be_visible()

        self.page.get_by_label("Demo response").select_option("empty")
        run.click()
        expect(self.page.get_by_role("status")).to_have_text("No region flagged")
        expect(self.page.get_by_role("img", name="Uploaded cervix photo")).to_be_visible()
        expect(box).to_have_count(0)
        expect(self.page.get_by_text("Probability unavailable", exact=True)).to_have_count(0)

    def test_inference_failure_can_be_retried_without_reselecting_photo(self) -> None:
        self.upload_photo()
        response = self.page.get_by_label("Demo response")
        run = self.page.get_by_role("button", name="Run demo")
        response.select_option("failure")
        run.click()
        expect(self.page.get_by_role("alert")).to_contain_text("Choose another demo response and try again.")
        expect(self.page.get_by_role("status")).to_be_empty()
        expect(self.page.get_by_role("img", name="Flagged region 1")).to_have_count(0)

        response.select_option("flagged")
        run.click()
        expect(self.page.get_by_role("img", name="Flagged region 1")).to_be_visible()
        expect(self.page.get_by_role("alert")).to_be_empty()
