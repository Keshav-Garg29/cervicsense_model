/**
 * Return simulated flagged regions in displayed-source pixel coordinates.
 * @param {HTMLImageElement} photo Decoded original photo
 * @param {string} response Demo response selected by the operator
 * @returns {Promise<{x: number, y: number, width: number, height: number}[]>}
 */
export async function predict(photo, response) {
  if (response === "failure") {
    throw new Error("Simulated inference failure");
  }
  if (response === "empty") {
    return [];
  }

  const { naturalWidth, naturalHeight } = photo;
  return [{
    x: naturalWidth * 0.2,
    y: naturalHeight * 0.25,
    width: naturalWidth * 0.3,
    height: naturalHeight * 0.25,
  }];
}
