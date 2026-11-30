// main.ts — news-image-20261129 entry (Node 22, standard library only).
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
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

// PNG signature: 137 80 78 71 13 10 26 10.
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

// CRC-32 (IEEE 802.3, polynomial 0xedb88320, reflected) — the checksum PNG uses.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let crc = 0xffffffff;
  for (const byte of buf) {
    crc = CRC_TABLE[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function main(): void {
  const src = join(HERE, "entry.png");
  const data = readFileSync(src);

  // 1. PNG signature.
  if (data.length < 8 || !data.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail("entry.png does not start with the PNG signature");
  }

  // 2. Walk every chunk, checking structure and CRC-32.
  let offset = 8;
  let sawIhdr = false;
  let lastType = "";
  while (offset < data.length) {
    if (offset + 8 > data.length) {
      fail(`truncated chunk header at offset ${offset}`);
    }
    const length = data.readUInt32BE(offset);
    const type = data.subarray(offset + 4, offset + 8).toString("latin1");
    const chunkEnd = offset + 12 + length;
    if (chunkEnd > data.length) {
      fail(`truncated ${type} chunk at offset ${offset}`);
    }
    const storedCrc = data.readUInt32BE(offset + 8 + length);
    const computedCrc = crc32(data.subarray(offset + 4, offset + 8 + length));
    if (storedCrc !== computedCrc) {
      fail(`${type} chunk at offset ${offset} has a bad CRC-32`);
    }
    if (type === "IHDR") {
      if (sawIhdr) {
        fail("multiple IHDR chunks");
      }
      if (offset !== 8) {
        fail("IHDR is not the first chunk");
      }
      if (length !== 13) {
        fail(`IHDR has length ${length}, expected 13`);
      }
      const width = data.readUInt32BE(offset + 8);
      const height = data.readUInt32BE(offset + 12);
      if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
        fail(`IHDR declares ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
      }
      sawIhdr = true;
    }
    if (type === "IEND" && length !== 0) {
      fail("IEND chunk has a non-zero length");
    }
    lastType = type;
    offset = chunkEnd;
  }

  // 3. IHDR must be present and IEND must be the last chunk — nothing after it.
  if (!sawIhdr) {
    fail("no IHDR chunk found");
  }
  if (lastType !== "IEND") {
    fail("no IEND chunk at the end of the file");
  }

  mkdirSync(OUT_DIR, { recursive: true });
  writeFileSync(join(OUT_DIR, "entry.png"), data);
  console.log(
    `main.ts: copied entry.png -> ${join(OUT_DIR, "entry.png")} (${data.length} bytes, ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT})`,
  );
}

main();
