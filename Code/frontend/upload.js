import { predict } from "./demo-predictor.js";
import { colorPhotoType } from "./photo-format.js";

const form = document.querySelector("#upload-form");
const fileInput = document.querySelector("#photo");
const responseInput = document.querySelector("#demo-result");
const submit = form.querySelector("button");
const preview = document.querySelector("#preview");
const status = document.querySelector("#status");
const error = document.querySelector("#error");

let photoUrl;
let submissionId = 0;

function setRunning(running) {
  submit.disabled = running;
  responseInput.disabled = running;
}

// Invalidate pending work and release the local preview when the selection changes.
function clearResult() {
  submissionId += 1;
  if (photoUrl) {
    URL.revokeObjectURL(photoUrl);
  }
  photoUrl = undefined;
  preview.replaceChildren();
  preview.hidden = true;
  status.textContent = "";
  error.textContent = "";
  setRunning(false);
}

// Check the file bytes, then let the browser decode the original photo.
async function decodePhoto(file) {
  const type = await colorPhotoType(file);
  if (!type) {
    throw new Error("Unsupported photo format");
  }

  const url = URL.createObjectURL(file.slice(0, file.size, type));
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
    const probability = "Probability unavailable";
    box.setAttribute("aria-description", probability);
    box.style.left = `${x / photo.naturalWidth * 100}%`;
    box.style.top = `${y / photo.naturalHeight * 100}%`;
    box.style.width = `${width / photo.naturalWidth * 100}%`;
    box.style.height = `${height / photo.naturalHeight * 100}%`;
    const label = document.createElement("span");
    label.textContent = probability;
    box.append(label);
    preview.append(box);
  });
  if (boxes.length === 0) {
    status.textContent = "No region flagged";
  } else {
    const regionLabel = boxes.length === 1 ? "region" : "regions";
    status.textContent = `${boxes.length} ${regionLabel} flagged`;
  }
}

function resetSelection() {
  clearResult();
  status.textContent = fileInput.files.length ? "Ready to run the demo." : "Choose a photo and run the demo.";
}

fileInput.addEventListener("change", resetSelection);
responseInput.addEventListener("change", resetSelection);

// Publish the photo and its prediction only while this submission is current.
async function runDemo(file, response, activeSubmission) {
  try {
    const { photo, url } = await decodePhoto(file);
    if (activeSubmission !== submissionId) {
      URL.revokeObjectURL(url);
      return;
    }
    photoUrl = url;
    preview.replaceChildren(photo);
    preview.hidden = false;
    status.textContent = "Running demo…";
    const boxes = await predict(file, response);
    if (activeSubmission === submissionId) {
      renderRegions(photo, boxes);
    }
  } catch (failure) {
    if (activeSubmission === submissionId) {
      status.textContent = "";
      // If the preview exists, the photo decoded and the prediction failed.
      if (photoUrl && response === "trained" && !(failure instanceof RangeError)) {
        error.textContent = "Model 1 inference failed. Check that the server has a trained checkpoint and try again.";
        return;
      }
      error.textContent = failure instanceof RangeError ? failure.message : photoUrl
        ? "The demo could not produce a result. Choose another demo response and try again."
        : "Could not open this photo. Choose a valid color JPEG or PNG and try again.";
    }
  } finally {
    if (activeSubmission === submissionId) {
      setRunning(false);
    }
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  clearResult();
  const file = fileInput.files[0];
  if (!file) {
    error.textContent = "Choose a JPEG or PNG photo to continue.";
    fileInput.focus();
    return;
  }

  setRunning(true);
  status.textContent = "Preparing photo…";
  void runDemo(file, responseInput.value, submissionId);
});
