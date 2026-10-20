// Upload the page's media (site/media, after `python tools/build.py`) to a Vercel Blob
// public store, keeping the same paths under krl-launch/.
//
//   node tools/upload-media.mjs --dry-run      list what would go up, no network
//   npm i @vercel/blob
//   BLOB_READ_WRITE_TOKEN=... node tools/upload-media.mjs
//
// Then build the production page against the printed base URL:
//   python tools/build.py --media-base <base> --out dist
import { readdirSync, statSync, createReadStream } from "node:fs";
import { join, relative, extname, sep } from "node:path";
import { fileURLToPath } from "node:url";

const MEDIA = fileURLToPath(new URL("../site/media/", import.meta.url));
const PREFIX = "krl-launch";
const dryRun = process.argv.includes("--dry-run");
const TYPES = { ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4" };

function walk(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((d) =>
    d.isDirectory() ? walk(join(dir, d.name)) : [join(dir, d.name)]
  );
}

const files = walk(MEDIA).map((file) => ({
  file,
  pathname: `${PREFIX}/${relative(MEDIA, file).split(sep).join("/")}`,
  size: statSync(file).size,
}));
const total = files.reduce((n, f) => n + f.size, 0);
console.log(`${files.length} files, ${(total / 1e6).toFixed(1)} MB, to ${PREFIX}/`);

if (dryRun) {
  for (const f of files) console.log(`  ${(f.size / 1e6).toFixed(2).padStart(7)} MB  ${f.pathname}`);
  process.exit(0);
}

if (!process.env.BLOB_READ_WRITE_TOKEN) {
  console.error("Set BLOB_READ_WRITE_TOKEN (Vercel dashboard > Storage > your Blob store).");
  process.exit(1);
}

const { put } = await import("@vercel/blob");
let base = "";
for (const f of files) {
  const res = await put(f.pathname, createReadStream(f.file), {
    access: "public",
    addRandomSuffix: false,
    allowOverwrite: true,
    contentType: TYPES[extname(f.file).toLowerCase()] || "application/octet-stream",
    multipart: f.size > 20e6,
  });
  console.log(`  ${res.url}`);
  if (!base) base = res.url.slice(0, res.url.indexOf(`/${PREFIX}/`) + PREFIX.length + 1);
}
console.log(`\nMedia base: ${base}\nNext: python tools/build.py --media-base ${base} --out dist`);
