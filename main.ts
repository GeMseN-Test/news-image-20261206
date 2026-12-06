// main.ts — copy the pre-rendered entry.png to /output/entry.png.
// Node 22 stdlib only. No network. Deterministic: same bytes every run.
// All checks run on the SOURCE before anything is copied.
import { copyFileSync, chmodSync, statSync, readFileSync } from "node:fs";
import { mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const dst = join(outDir, "entry.png");

const buf = readFileSync(src);
if (buf.length > 1024 * 1024) {
  throw new Error("entry.png exceeds 1 MiB: " + buf.length + " bytes");
}
const isJpeg = buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff;
const isPng =
  buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47;
if (!isJpeg && !isPng) {
  throw new Error("entry.png is not JPEG or PNG");
}

function jpegSize(b) {
  let off = 2;
  while (off + 9 < b.length) {
    if (b[off] !== 0xff) break;
    const marker = b[off + 1];
    const len = b.readUInt16BE(off + 2);
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { h: b.readUInt16BE(off + 5), w: b.readUInt16BE(off + 7) };
    }
    off += 2 + len;
  }
  return null;
}
const size = isPng
  ? { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) }
  : jpegSize(buf);
if (!size || size.w !== 1024 || size.h !== 1024) {
  throw new Error(
    "entry.png must be 1024x1024, got " + JSON.stringify(size)
  );
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
chmodSync(dst, 0o644);
console.log("wrote " + dst + " (" + buf.length + " bytes)");
