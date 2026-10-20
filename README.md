# KRL launch

Dr Krishan Bir Chaudhary at the Pratyabartan Puja, Munshir Bheri, 17 and 18 October 2026.
A one-scroll report in English, Hindi and Bangla. Preview only: not deployed, `noindex` on.

## Folders

| Folder | What it is |
|---|---|
| `brief/` | The Google Doc brief, as `.txt` and `.docx` |
| `drive/` | The KBCDG Drive folder as downloaded. Copy of record: `drive/index.html` |
| `src/` | The page you edit: `index.html`, `site.css`, `site.js`, `vercel.json` |
| `site/` | Built output with media next to it, for local preview. Do not edit by hand |
| `tools/` | `build.py`, `serve.mjs` (local preview), `upload-media.mjs` (Vercel Blob) |

## Preview locally

```bash
python tools/build.py
node tools/serve.mjs 5173
```

Open http://localhost:5173 (add `?lang=hi` or `?lang=bn`).

`build.py` copies only the media the page uses, makes poster frames for the clips,
and checks every sentence against `drive/index.html` in all three languages.
It fails if a line goes missing, if a `-copy` file, a motorcade clip, the red-carpet
clip or the misnamed Deeksha file is referenced, or if Chaudhury / Bhattacharjee appears.

## Films of this visit (Instagram, Facebook)

When the organisers send the three links, paste them into `FILMS` at the top of
`src/site.js`, then rebuild. They play in place. The note and the empty slots disappear.
Do not use the 2025 darshanarthi reels.

## Going live (only when Shobh says so)

1. Make a Vercel Blob public store and copy its read-write token.
2. `npm i @vercel/blob` then `BLOB_READ_WRITE_TOKEN=... node tools/upload-media.mjs`
   (`--dry-run` lists the 75 files, 341 MB, first).
3. `python tools/build.py --media-base <printed base> --out dist`
4. Deploy `dist/` as a new Vercel project (not over bks-pujo, bks-pujoo or the sponsorship site).
   Preview first. Remove `noindex` from `src/index.html` and `src/vercel.json` only for production.
