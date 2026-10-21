# KRL launch

Dr Krishan Bir Chaudhary at the Pratyabartan Puja, Munshir Bheri, 17 and 18 October 2026.
Live at https://bks-national-president-visit-calcutta.vercel.app (English, Hindi, Bangla). `noindex` is still on.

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
and checks the copy (see below). It also fails if a `-copy` file, a motorcade clip,
the red-carpet clip or the misnamed Deeksha file is referenced, or if Chaudhury /
Bhattacharjee appears.

## The words

The copy is the organisers' account of the Pratyabartan Durga Puja (Shashthi and Saptami,
the Puja prangan, the integrated farm, the Krishi Ratna League). It lives in `src/index.html`
as `data-en` / `data-hi` / `data-bn` on each line; `tools/copy_v2.py` records the rewrite from
the first-draft report. `build.py` fails if a line is missing a language, or if photo-describing
phrases ("not named", "no clock", "stamped", "bamboo pavilion") come back.

## Instagram reels

The section "The Puja on Instagram" (`#reels` in `src/index.html`) embeds visitors' 2026 reels of the
Puja so they play on the page. To add one, copy an `ig-card` figure and change the reel id and handle.

## Going live (only when Shobh says so)

1. Make a Vercel Blob public store and copy its read-write token.
2. `npm i @vercel/blob` then `BLOB_READ_WRITE_TOKEN=... node tools/upload-media.mjs`
   (`--dry-run` lists the 75 files, 341 MB, first).
3. `python tools/build.py --media-base <printed base> --out dist`
4. Deploy `dist/` as a new Vercel project (not over bks-pujo, bks-pujoo or the sponsorship site).
   Preview first. Remove `noindex` from `src/index.html` and `src/vercel.json` only for production.
