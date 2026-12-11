// The local Python handler uses the same image transform as training.
export async function predict(file, response) {
  const result = await fetch(`/predict/${response}`, { method: "POST", body: file });
  if (result.status === 413) {
    throw new RangeError("Choose a photo no larger than 32 MiB.");
  }
  if (!result.ok) {
    throw new Error("Demo inference failed");
  }
  return result.json();
}
