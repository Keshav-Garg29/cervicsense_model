import { predict } from "./demo-predictor.js";

const form = document.querySelector("#upload-form");
const fileInput = document.querySelector("#photo");
const responseInput = document.querySelector("#demo-result");
const submit = form.querySelector("button");
const preview = document.querySelector("#preview");
const regions = document.querySelector("#regions");
const status = document.querySelector("#status");
const error = document.querySelector("#error");

const imageTypes = [
  { mime: "image/jpeg", signature: [0xff, 0xd8, 0xff] },
  { mime: "image/png", signature: [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a] },
];
let photoUrl;
let request = 0;

// Invalidate pending work and release the local preview when the selection changes.
function clearResult() {
  request += 1;
  URL.revokeObjectURL(photoUrl ?? "");
  photoUrl = undefined;
  preview.replaceChildren();
  preview.hidden = true;
  regions.replaceChildren();
  regions.hidden = true;
  status.textContent = "";
  error.textContent = "";
  submit.disabled = false;
}

// Check the file bytes, then let the browser decode the original photo.
async function decodePhoto(file) {
  const bytes = new Uint8Array(await file.slice(0, 8).arrayBuffer());
  const type = imageTypes.find(({ signature }) => signature.every((byte, index) => bytes[index] === byte));
  if (!type) {
    throw new Error("Unsupported photo format");
  }

  const url = URL.createObjectURL(file.slice(0, file.size, type.mime));
  const photo = new Image();
  photo.alt = "Uploaded cervix photo";
  photo.src = url;
  try {
    await photo.decode();
    return { photo, url };
  } catch (failure) {
    URL.revokeObjectURL(url);
    throw failure;
  }
}

// Express source coordinates as percentages of the uncropped photo.
function renderRegions(photo, boxes) {
  boxes.forEach(({ x, y, width, height }, index) => {
    const name = `Flagged region ${index + 1}`;
    const box = document.createElement("div");
    box.className = "region-box";
    box.setAttribute("role", "img");
    box.setAttribute("aria-label", name);
    box.style.left = `${x / photo.naturalWidth * 100}%`;
    box.style.top = `${y / photo.naturalHeight * 100}%`;
    box.style.width = `${width / photo.naturalWidth * 100}%`;
    box.style.height = `${height / photo.naturalHeight * 100}%`;
    const marker = document.createElement("span");
    marker.textContent = String(index + 1);
    box.append(marker);
    preview.append(box);

    const entry = document.createElement("li");
    const probability = document.createElement("span");
    probability.textContent = "Probability unavailable";
    entry.append(`${name} · `, probability);
    regions.append(entry);
  });
  regions.hidden = boxes.length === 0;
  status.textContent = boxes.length ? "" : "No region flagged";
}

fileInput.addEventListener("change", () => {
  clearResult();
  status.textContent = fileInput.files.length ? "Ready to run the demo." : "Choose a photo and run the demo.";
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearResult();
  const currentRequest = request;
  const file = fileInput.files[0];
  const response = responseInput.value;
  if (!file) {
    error.textContent = "Choose a JPEG or PNG photo to continue.";
    fileInput.focus();
    return;
  }

  submit.disabled = true;
  status.textContent = "Preparing photo…";
  try {
    const { photo, url } = await decodePhoto(file);
    if (currentRequest !== request) {
      URL.revokeObjectURL(url);
      return;
    }
    photoUrl = url;
    preview.replaceChildren(photo);
    preview.hidden = false;
    status.textContent = "Running demo…";
    const boxes = await predict(photo, response);
    if (currentRequest === request) {
      renderRegions(photo, boxes);
    }
  } catch {
    if (currentRequest === request) {
      status.textContent = "";
      error.textContent = photoUrl
        ? "The demo could not produce a result. Choose another demo response and try again."
        : "Could not open this photo. Choose a valid JPEG or PNG and try again.";
    }
  } finally {
    if (currentRequest === request) {
      submit.disabled = false;
    }
  }
});
