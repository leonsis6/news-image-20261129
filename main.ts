// main.ts — news-image-20261128 entry (Node 22, standard library only).
//
// The entry image lives beside this file as entry.png. Running this program
// copies it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output) after
// proving the file is a whole, undamaged 1024x1024 PNG: the 8-byte PNG
// signature, an IHDR chunk declaring 1024x1024, a valid CRC-32 on every
// chunk, an IEND chunk at the end, and nothing after it. A file that fails
// any of those checks is refused with a non-zero exit instead of being
// copied, so a truncated render can never be submitted by accident.
//
// Deterministic: the same entry.png bytes always produce the same output
// bytes, and the program reads nothing else and reaches no network.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");
const DEST_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const DEST = join(DEST_DIR, "entry.png");

const SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function die(reason: string): never {
  console.error(`main.ts: entry.png rejected: ${reason}`);
  process.exit(1);
}

// CRC-32, PNG polynomial 0xEDB88320, built once at startup.
function makeCrcTable(): Uint32Array {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
}

const TABLE = makeCrcTable();

function crc32(bytes: Buffer): number {
  let c = 0xffffffff;
  for (const b of bytes) {
    c = TABLE[(c ^ b) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

// Walk the chunk stream, checking every chunk's CRC, and return the IHDR
// dimensions. Rejects anything that is not a complete PNG.
function checkPng(buf: Buffer): { width: number; height: number } {
  if (buf.length < 8 || !buf.subarray(0, 8).equals(SIGNATURE)) {
    die("bad PNG signature");
  }
  let off = 8;
  let width = 0;
  let height = 0;
  let sawIHDR = false;
  let sawIEND = false;
  while (off + 8 <= buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString("latin1", off + 4, off + 8);
    if (off + 12 + len > buf.length) {
      die(`truncated ${type} chunk`);
    }
    const data = buf.subarray(off + 8, off + 8 + len);
    const stored = buf.readUInt32BE(off + 8 + len);
    const actual = crc32(Buffer.concat([Buffer.from(type, "latin1"), data]));
    if (actual !== stored) {
      die(`bad CRC in ${type} chunk`);
    }
    if (type === "IHDR") {
      if (len !== 13) {
        die("bad IHDR length");
      }
      width = data.readUInt32BE(0);
      height = data.readUInt32BE(4);
      sawIHDR = true;
    }
    off += 12 + len;
    if (type === "IEND") {
      if (len !== 0) {
        die("bad IEND length");
      }
      sawIEND = true;
      break;
    }
  }
  if (!sawIHDR) {
    die("no IHDR chunk");
  }
  if (!sawIEND) {
    die("no IEND chunk — file is truncated");
  }
  if (off !== buf.length) {
    die("trailing bytes after IEND");
  }
  if (width !== 1024 || height !== 1024) {
    die(`IHDR is ${width}x${height}, expected 1024x1024`);
  }
  return { width, height };
}

const bytes = readFileSync(SOURCE);
const { width, height } = checkPng(bytes);
mkdirSync(DEST_DIR, { recursive: true });
writeFileSync(DEST, bytes);
console.log(
  `main.ts: copied entry.png -> ${DEST} (${bytes.length} bytes, ${width}x${height})`,
);
