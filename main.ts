// THE DECEMBER DISPATCH — news-image-20261204
// The edition image is rendered by render.py (Python + Pillow) and
// committed as entry.png. This program only copies it into the output
// directory, so both grader runs write byte-identical output.
// Node 22 standard library only. No network, no clock, no randomness.
// The output directory is provided by the grader: this program never
// creates, empties, removes or lists it, and never touches /input.
import { chmodSync, copyFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const IMAGE = "entry.png";
const dest = join(outDir, IMAGE);

copyFileSync(join(here, IMAGE), dest);
chmodSync(dest, 0o644);
