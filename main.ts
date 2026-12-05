// news-image-20261205 entry (Node 22, standard library only).
//
// The front page is drawn by draw_frontpage.py into entry.png next to
// this file. This program copies that image verbatim to /output/entry.png
// and proves the copy is byte-identical with sha256, so the graded
// image is exactly the one the builder reviewed twice.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC_PATH = join(HERE, "entry.png");
const OUT_DIR = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");
const DST_PATH = join(OUT_DIR, "entry.png");

// Gate limits from the competition kit: at most 1 MiB, at most 1024x1024.
const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const IEND_TAIL = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function sha256Hex(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function fail(msg) {
  console.error(`main.ts: ${msg}`);
  process.exit(1);
}

function checkPng(buf) {
  if (buf.length < 33) fail(`entry.png is only ${buf.length} bytes, not a PNG`);
  if (!buf.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("entry.png does not start with the PNG signature");
  }
  // IHDR chunk: length 13 at offset 8, type "IHDR" at 12, width/height
  // big-endian uint32 at 16 and 20.
  if (buf.readUInt32BE(8) !== 13 || buf.toString("ascii", 12, 16) !== "IHDR") {
    fail("entry.png has no IHDR chunk where a PNG must have one");
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    fail(`entry.png is ${width}x${height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }
  // IHDR bytes 24 (bit depth) and 25 (colour type): report them so a
  // bad render is visible in the log, and refuse exotic colour types.
  const bitDepth = buf[24];
  const colourType = buf[25];
  if (![0, 2, 3, 4, 6].includes(colourType)) {
    fail(`entry.png has unknown PNG colour type ${colourType}`);
  }
  if (!buf.subarray(buf.length - 12).equals(IEND_TAIL)) {
    fail("entry.png does not end with a proper IEND chunk (truncated?)");
  }
  return { width, height, bitDepth, colourType };
}

function main() {
  if (!existsSync(SRC_PATH)) fail(`missing ${SRC_PATH} — run draw_frontpage.py first`);
  const src = readFileSync(SRC_PATH);
  if (src.length > MAX_BYTES) {
    fail(`entry.png is ${src.length} bytes, over the 1 MiB cap`);
  }
  const { width, height, bitDepth, colourType } = checkPng(src);
  const srcHash = sha256Hex(src);

  // The grader mounts the output folder: create it if missing, and
  // never remove it (removal fails with EBUSY on a mounted folder).
  mkdirSync(OUT_DIR, { recursive: true });
  copyFileSync(SRC_PATH, DST_PATH);

  const dst = readFileSync(DST_PATH);
  const dstHash = sha256Hex(dst);
  if (dstHash !== srcHash) {
    fail(`copy mismatch: src ${srcHash} != dst ${dstHash}`);
  }
  if (dst.length !== src.length) {
    fail(`copy size mismatch: src ${src.length} != dst ${dst.length}`);
  }
  console.log(
    `entry.png copied: ${width}x${height}, ${src.length} bytes, ` +
      `bit depth ${bitDepth}, colour type ${colourType}, sha256 ${srcHash}`,
  );
}

main();
