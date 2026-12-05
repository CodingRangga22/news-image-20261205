// Entry point for the news-image-20261205 submission.
// The artwork is produced ahead of time by compose.py (which renders
// entry.png from news.json plus the procedural scene assets drawn by
// draw-cards-20261205.py). This program verifies that entry.png is a
// genuine PNG of exactly 1024x1024 pixels and at most 1 MiB, then
// copies it into the directory named by MAKEFUN_OUTPUT_DIR.
import { copyFileSync, existsSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const LIMIT_BYTES = 1024 * 1024;
const EXPECTED_SIDE = 1024;

function pngSide(buf: Buffer): number {
  const signature = "89504e470d0a1a0a";
  if (buf.subarray(0, 8).toString("hex") !== signature) {
    throw new Error("entry.png is not a PNG file");
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width !== height) {
    throw new Error(`entry.png is not square: ${width}x${height}`);
  }
  return width;
}

function main(): void {
  const here = new URL(".", import.meta.url).pathname;
  const source = join(here, "entry.png");
  if (!existsSync(source)) {
    throw new Error("entry.png missing; run draw-cards then compose first");
  }
  const buf = readFileSync(source);
  if (buf.length > LIMIT_BYTES) {
    throw new Error(`entry.png exceeds 1 MiB: ${buf.length} bytes`);
  }
  const side = pngSide(buf);
  if (side !== EXPECTED_SIDE) {
    throw new Error(`entry.png side is ${side}, expected ${EXPECTED_SIDE}`);
  }
  const outDir = process.env.MAKEFUN_OUTPUT_DIR;
  if (!outDir) {
    throw new Error("MAKEFUN_OUTPUT_DIR is not set");
  }
  const target = join(outDir, "entry.png");
  copyFileSync(source, target);
  const written = statSync(target).size;
  if (written !== buf.length) {
    throw new Error("copied file size mismatch");
  }
  console.log(`entry.png verified (${side}x${side}, ${written} bytes) -> ${target}`);
}

main();
