// main.ts - news-image-20261205 entrypoint.
//
// Edition note (V2 build, 5 Dec 2026): this entrypoint is unchanged in
// behaviour for the expanded edition. It verifies and copies whichever
// entry.png sits beside it, the 18-story V1 page or the expanded V2
// page, so the same byte and dimension gates apply to both editions.
//
// Reads entry.png from this repository, verifies it is a whole PNG inside
// the competition gate (at most 1 MiB, at most 1024 by 1024 pixels), and
// writes the verified bytes to MAKEFUN_OUTPUT_DIR (default /output) as
// entry.png. Standard library only; no network, no environment secrets.
// Deterministic: the same entry.png always produces the same output bytes.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join, resolve } from "node:path";

const MAX_BYTES = 1048576;
const MAX_DIM = 1024;
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function fail(message: string): never {
  throw new Error("main.ts: " + message);
}

// CRC-32 (IEEE 802.3), used to check every PNG chunk's stored checksum.
// The chunk walk below verifies each chunk rather than trusting a
// header-only parse, so a truncated or mislabelled file fails here
// instead of at the grader; the 5 Dec edition keeps this exact gate.
const CRC_TABLE: number[] = [];
for (let n = 0; n < 256; n++) {
  let c = n;
  for (let k = 0; k < 8; k++) {
    c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  }
  CRC_TABLE.push(c >>> 0);
}

function crc32(bytes: Uint8Array, start: number, end: number): number {
  let crc = 0xffffffff;
  for (let i = start; i < end; i++) {
    crc = CRC_TABLE[(crc ^ bytes[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function u32be(bytes: Uint8Array, offset: number): number {
  return (
    ((bytes[offset] << 24) |
      (bytes[offset + 1] << 16) |
      (bytes[offset + 2] << 8) |
      bytes[offset + 3]) >>>
    0
  );
}

function chunkType(bytes: Uint8Array, offset: number): string {
  return String.fromCharCode(
    bytes[offset + 4],
    bytes[offset + 5],
    bytes[offset + 6],
    bytes[offset + 7],
  );
}

function findEntryPng(): string {
  const here = dirname(fileURLToPath(import.meta.url));
  const candidates = [join(here, "entry.png"), resolve("entry.png")];
  for (const candidate of candidates) {
    try {
      readFileSync(candidate);
      return candidate;
    } catch {
      // Try the next location.
    }
  }
  fail("entry.png not found next to main.ts or in the working directory");
}

function main(): void {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  const input = findEntryPng();
  const bytes = new Uint8Array(readFileSync(input));

  if (bytes.length > MAX_BYTES) {
    fail(
      `entry.png is ${bytes.length} bytes, over the ${MAX_BYTES} byte gate`,
    );
  }
  if (
    bytes.length < 8 ||
    !PNG_SIGNATURE.every((value, index) => bytes[index] === value)
  ) {
    fail("entry.png is not a PNG (bad signature)");
  }

  // Walk every chunk: each one must be whole, checksummed, and in order.
  // The file must end exactly at IEND, with no trailing bytes.
  let offset = 8;
  let sawIHDR = false;
  let sawIEND = false;
  let width = 0;
  let height = 0;
  while (offset + 8 <= bytes.length) {
    const length = u32be(bytes, offset);
    const type = chunkType(bytes, offset);
    const dataStart = offset + 8;
    const dataEnd = dataStart + length;
    const crcEnd = dataEnd + 4;
    if (crcEnd > bytes.length) {
      fail(`chunk ${type} is truncated`);
    }
    const stored = u32be(bytes, dataEnd);
    const actual = crc32(bytes, offset + 4, dataEnd);
    if (stored !== actual) {
      fail(`chunk ${type} has a bad CRC`);
    }
    if (type === "IHDR") {
      if (length !== 13) {
        fail("IHDR chunk has the wrong length");
      }
      width = u32be(bytes, dataStart);
      height = u32be(bytes, dataStart + 4);
      const bitDepth = bytes[dataStart + 8];
      const colorType = bytes[dataStart + 9];
      const compression = bytes[dataStart + 10];
      const filter = bytes[dataStart + 11];
      const interlace = bytes[dataStart + 12];
      if (![1, 2, 4, 8, 16].includes(bitDepth)) {
        fail(`IHDR reports an impossible bit depth: ${bitDepth}`);
      }
      if (![0, 2, 3, 4, 6].includes(colorType)) {
        fail(`IHDR reports an impossible colour type: ${colorType}`);
      }
      if (compression !== 0 || filter !== 0 || interlace > 1) {
        fail("IHDR reports an unsupported compression, filter or " +
          "interlace method");
      }
      sawIHDR = true;
    }
    if (type === "IEND") {
      if (length !== 0) {
        fail("IEND chunk must be empty");
      }
      if (crcEnd !== bytes.length) {
        fail("trailing bytes after IEND");
      }
      sawIEND = true;
    }
    offset = crcEnd;
  }
  if (!sawIHDR) {
    fail("no IHDR chunk: not a readable PNG");
  }
  if (!sawIEND) {
    fail("no IEND chunk: PNG is truncated");
  }
  if (offset !== bytes.length) {
    fail("trailing bytes after IEND");
  }
  if (width === 0 || height === 0) {
    fail("IHDR reports zero width or height");
  }
  if (width > MAX_DIM || height > MAX_DIM) {
    fail(`image is ${width}x${height}, over the ${MAX_DIM}x${MAX_DIM} gate`);
  }

  mkdirSync(outDir, { recursive: true });
  const outPath = join(outDir, "entry.png");
  writeFileSync(outPath, bytes);
  // Read the written file back and compare: the output must be the exact
  // verified bytes, so two runs over the same entry.png are byte-identical.
  const written = new Uint8Array(readFileSync(outPath));
  if (
    written.length !== bytes.length ||
    !written.every((value, index) => value === bytes[index])
  ) {
    fail(`re-read of ${outPath} differs from the verified input bytes`);
  }
  console.log(
    `OK: entry.png ${bytes.length} bytes, ${width}x${height}, PNG ` +
      `signature and IEND verified, wrote ${outPath}`,
  );
}

main();
