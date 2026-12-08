const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const PNG_COLOR_TYPES = [2, 3, 6]; // RGB, indexed color, and RGB with alpha

// Read the component count from the JPEG frame header before image data starts.
function hasThreeJpegComponents(bytes) {
  let offset = 2;
  while (offset + 1 < bytes.length && bytes[offset] === 0xff) {
    while (bytes[offset] === 0xff) {
      offset += 1;
    }
    const marker = bytes[offset++];
    if (marker === 0xda || marker === 0xd9 || offset + 1 >= bytes.length) {
      return false;
    }
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) {
      continue;
    }

    const length = bytes[offset] * 256 + bytes[offset + 1];
    if (length < 2 || offset + length > bytes.length) {
      return false;
    }
    // Frame markers exclude the Huffman table, extension, and arithmetic table.
    if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
      return length >= 17 && bytes[offset + 7] === 3;
    }
    offset += length;
  }
  return false;
}

// The browser decodes the photo after this header check verifies color input.
export async function colorPhotoType(file) {
  const header = new Uint8Array(await file.slice(0, 26).arrayBuffer());
  if (PNG_SIGNATURE.every((byte, index) => header[index] === byte)) {
    return PNG_COLOR_TYPES.includes(header[25]) ? "image/png" : null;
  }
  if (header[0] === 0xff && header[1] === 0xd8) {
    const bytes = new Uint8Array(await file.arrayBuffer());
    return hasThreeJpegComponents(bytes) ? "image/jpeg" : null;
  }
  return null;
}
