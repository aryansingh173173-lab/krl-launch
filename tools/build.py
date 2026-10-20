"""Build the KRL launch page.

Local preview build (media copied next to the page):
    python tools/build.py

Production build, media served from a Vercel Blob public store:
    python tools/build.py --media-base https://<store>.public.blob.vercel-storage.com/krl-launch --out dist

What it does:
  1. Copies only the media src/index.html uses, from drive/ (the KBCDG Drive folder).
     Refuses -copy files, the motorcade clips, the red-carpet clip, and the misnamed Deeksha file.
  2. Makes a poster frame for every clip so a preload="none" video is not a black box.
  3. Adds width and height to every image so the page does not jump while photographs load.
  4. Checks that every line exists in English, Hindi and Bangla, and that no line reads like a
     description of photographs ("not named", "no clock", "stamped"...). The words are the
     organisers' account of the Pratyabartan Durga Puja (see tools/copy_v2.py), so the
     first-draft report in drive/index.html is only compared on request: --check-source.
"""
import argparse
import re
import shutil
import subprocess
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DRIVE = ROOT / "drive"
POSTER_CACHE = ROOT / "build-cache" / "posters"

# Files the brief keeps off the page.
BANNED = [
    (re.compile(r"-copy\."), "files with -copy in the name are skipped"),
    (re.compile(r"_motorcade_"), "motorcade clips: arrival or departure is not settled"),
    (re.compile(r"_arrival_03_red-carpet"), "red-carpet arrival clip is a weak frame"),
    (re.compile(r"(^|/)18_press_minister_deeksha-kohli-sansad-tv_landscape\.jpg$"), "misnamed: that file is the welcome, not Deeksha"),
]

# Deliberate differences from drive/index.html. Everything else must match word for word.
EXPECTED_SOURCE_ONLY = {
    "पुजा का पोस्टर। প্রত্যাবর্তন। उस पर पंक्ति है শিকড়, সম্ভাবনা, সমৃদ্ধি। अर्थ है जड़ें, संभावना, समृद्धि। KarmYog for the 21st Century और भारतीय कृषक समाज एक साथ लिखे हैं।":
        "typo पुजा corrected to पूजा",
    "मेज से उठकर सब पूजा प्रांगण पहुँचे। केसरिया नेहरू जैकेट में डॉ. चौधरी का वहाँ स्वागत हुआ। महाचार्य सरकार अतिथियों के साथ चले। श्री जागर और उनका परिवार प्रतिमा तक साथ रहे। रात 10.33 बजे वे दुर्गा के सामने लाल फर्श पर खड़े थे। डॉ. चौधरी के हाथ जुड़े थे। महाचार्य सरकार, अब केसरिया पगड़ी में, माइक्रोफोन लिए हुए थे। फ्रेम पर छपा है: उत्तर 24 परगना, 17 अक्टूबर 2026, रात 10.33। पंडाल के पीछे शहर जगमगा रहा था।":
        "Jager kept in Latin inside Hindi, per the brief",
    "টেবিল থেকে সবাই পুজো প্রাঙ্গণে যান। গেরুয়া নেহরু জ্যাকেটে ড. চৌধুরীকে সেখানে অভ্যর্থনা জানানো হয়। মহাচার্য সরকার অতিথিদের সঙ্গে হাঁটেন। জাগার ও তাঁর পরিবার প্রতিমা পর্যন্ত আসেন। রাত ১০টা ৩৩-এ তাঁরা দুর্গার সামনে লাল মেঝেতে দাঁড়ান। ড. চৌধুরীর হাত জোড়া। মহাচার্য সরকার, এবার গেরুয়া পাগড়িতে, হাতে মাইক্রোফোন। ফ্রেমে ছাপা: উত্তর ২৪ পরগনা, ১৭ অক্টোবর ২০২৬, রাত ১০টা ৩৩। প্যান্ডালের পিছনে শহর জ্বলছিল।":
        "Jager kept in Latin inside Bangla, per the brief",
    "ভারতীয় কৃষক সমাজের মহিলা মণ্ডলের অধক্ষ্যা শ্রীমতী রিঙ্কু মজুমদার ঘোষ মণ্ডপে কথা বলেন এবং কৃষিবার্তাকে সাক্ষাৎকার দেন। মাঠে সংসদ টিভি ও কৃষিবার্তা।":
        "typo অধক্ষ্যা corrected to অধ্যক্ষা",
    # Reel buttons: the same words now live in site.js as button labels.
    "Previous": "reel button label, now in site.js", "पिछला": "reel button label, now in site.js", "আগের": "reel button label, now in site.js",
    "Next": "reel button label, now in site.js", "अगला": "reel button label, now in site.js", "পরের": "reel button label, now in site.js",
}

FORBIDDEN_WORDS = ["Chaudhury", "Bhattacharjee", "Kashi Bharata", "Harshriya", "nine letters"]

# Phrases from the first draft that read like someone describing photographs, not a site speaking.
# The page is the organisers' own account of the Puja; these must not come back.
OBSERVER_PHRASES = [
    "not named", "no clock", "printed clock", "file time", "stamped", "printed on",
    "bamboo pavilion", "in the pavilion", "this report", "words in anyone", "link to come",
    "photographs made at", "नाम नहीं", "घड़ी नहीं", "নাম নেই", "ঘড়ি নেই", "ছাপা",
]


def ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def make_poster(video: Path, poster: Path, ffmpeg: str) -> bool:
    poster.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-ss", "1.5", "-i", str(video), "-frames:v", "1",
        "-vf", "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease",
        "-q:v", "4", str(poster),
    ]
    return subprocess.run(cmd).returncode == 0 and poster.exists()


class Strings(HTMLParser):
    """Collects data-en / data-hi / data-bn values. Joins the two headline halves."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.by_lang = {"en": [], "hi": [], "bn": []}
        self.h1 = {"a": None, "b": None}
        self.incomplete = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-en" not in a:
            return
        cls = a.get("class", "") or ""
        for part in ("a", "b"):
            if f"h1-{part}" in cls.split():
                self.h1[part] = a
                return
        missing = [l for l in ("hi", "bn") if f"data-{l}" not in a]
        if missing:
            self.incomplete.append((a["data-en"], missing))
        for l in ("en", "hi", "bn"):
            if l in self.by_lang and f"data-{l}" in a:
                self.by_lang[l].append(a[f"data-{l}"])

    def finish(self):
        if self.h1["a"] and self.h1["b"]:
            for l in ("en", "hi", "bn"):
                self.by_lang[l].append(self.h1["a"][f"data-{l}"] + " " + self.h1["b"][f"data-{l}"])
        return self


def strings_of(text: str) -> Strings:
    p = Strings()
    p.feed(text)
    return p.finish()


def check_copy(built: str, against_source: bool) -> bool:
    out = strings_of(built)
    ok = True
    print("\nCopy check")
    page_text = " ".join(out.by_lang["en"] + out.by_lang["hi"] + out.by_lang["bn"]).lower()
    for phrase in OBSERVER_PHRASES:
        if phrase.lower() in page_text:
            ok = False
            print(f"  READS LIKE A PHOTO DESCRIPTION: '{phrase}'")
    for l in ("en", "hi", "bn"):
        print(f"  [{l}] {len(out.by_lang[l])} strings")
    if not against_source:
        return finish_checks(built, out, ok)
    src = strings_of((DRIVE / "index.html").read_text(encoding="utf-8"))
    print("  Against drive/index.html (first-draft copy of record):")
    for l in ("en", "hi", "bn"):
        s, o = set(src.by_lang[l]), set(out.by_lang[l])
        gone = s - o
        new = o - s
        unexpected = [x for x in gone if x not in EXPECTED_SOURCE_ONLY]
        expected = [x for x in gone if x in EXPECTED_SOURCE_ONLY]
        print(f"  [{l}] {len(s & o)} strings identical, {len(expected)} deliberate edits, {len(new)} added")
        for x in expected:
            print(f"      edit: {EXPECTED_SOURCE_ONLY[x]}")
        for x in sorted(new):
            short = x if len(x) < 90 else x[:87] + "..."
            print(f"      added: {short}")
        if unexpected:
            ok = False
            for x in unexpected:
                print(f"      MISSING FROM PAGE: {x[:120]}")
    return finish_checks(built, out, ok)


def finish_checks(built, out, ok):
    if out.incomplete:
        ok = False
        for en, miss in out.incomplete:
            print(f"  NOT TRILINGUAL ({', '.join(miss)} missing): {en[:80]}")
    for word in FORBIDDEN_WORDS:
        if word in built:
            ok = False
            print(f"  FORBIDDEN on the page: {word}")
    if "Harshariya" not in built:
        ok = False
        print("  Harshariya spelling not found")
    return ok


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="site", help="output folder (default: site)")
    ap.add_argument("--media-base", default="", help="absolute URL that replaces media/ (Vercel Blob). Media is not copied.")
    ap.add_argument("--check-source", action="store_true", help="also diff the words against drive/index.html (the first-draft report)")
    args = ap.parse_args()

    out_dir = (ROOT / args.out).resolve()
    base = args.media_base.rstrip("/")
    html = (SRC / "index.html").read_text(encoding="utf-8")
    ffmpeg = ffmpeg_exe()

    refs = sorted(set(re.findall(r'(?:src|href)="(media/[^"]+)"', html)))
    problems = []
    for ref in refs:
        rel = urllib.parse.unquote(ref[len("media/"):])
        for pat, why in BANNED:
            if pat.search(rel):
                problems.append(f"{rel}: {why}")
        if not (DRIVE / rel).is_file():
            problems.append(f"{rel}: not found in drive/")
    if problems:
        print("Media problems:\n  " + "\n  ".join(problems))
        sys.exit(1)

    out_dir.mkdir(parents=True, exist_ok=True)
    copied = 0
    for ref in refs:
        rel = urllib.parse.unquote(ref[len("media/"):])
        src_file = DRIVE / rel
        if not base:
            dest = out_dir / "media" / rel
            if not dest.exists() or dest.stat().st_size != src_file.stat().st_size:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dest)
                copied += 1

    def img_dims(m):
        tag = m.group(0)
        src = re.search(r'src="(media/[^"]+)"', tag)
        if not src or " width=" in tag:
            return tag
        rel = urllib.parse.unquote(src.group(1)[len("media/"):])
        with Image.open(DRIVE / rel) as im:
            w, h = im.size
        return tag[:-1] + f' width="{w}" height="{h}">'

    html = re.sub(r"<img\b[^>]*>", img_dims, html)

    posters = 0

    def video_poster(m):
        nonlocal posters
        tag = m.group(0)
        src = re.search(r'src="(media/[^"]+\.mp4)"', tag)
        if not src or " poster=" in tag:
            return tag
        rel = urllib.parse.unquote(src.group(1)[len("media/"):])
        name = Path(rel).stem + ".jpg"
        cached = POSTER_CACHE / name
        if not cached.exists():
            if not ffmpeg or not make_poster(DRIVE / rel, cached, ffmpeg):
                print(f"  no poster for {rel}")
                return tag
            posters += 1
        if not base:
            dest = out_dir / "media" / "posters" / name
            if not dest.exists() or dest.stat().st_size != cached.stat().st_size:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cached, dest)
        # The poster keeps the clip's proportions, so the video box (and its controls) can hug the picture.
        with Image.open(cached) as im:
            w, h = im.size
        return tag.replace(
            "<video ",
            f'<video poster="media/posters/{name}" width="{w}" height="{h}" style="--ar: {w} / {h}" ',
            1,
        )

    html = re.sub(r"<video\b[^>]*>", video_poster, html)

    if base:
        html = re.sub(r'((?:src|href|poster)=")media/', r"\g<1>" + base + "/", html)

    (out_dir / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "site.css", out_dir / "assets" / "site.css")
    shutil.copy2(SRC / "site.js", out_dir / "assets" / "site.js")
    shutil.copy2(SRC / "vercel.json", out_dir / "vercel.json")
    (out_dir / "index.html").write_text(html, encoding="utf-8", newline="\n")

    print(f"Built {out_dir / 'index.html'}")
    print(f"  {len(refs)} media files referenced, {copied} copied, {posters} new poster frames")
    if base:
        print(f"  media served from {base}/")

    if not check_copy(html, args.check_source):
        print("\nCopy check FAILED")
        sys.exit(2)
    print("\nCopy check passed")


if __name__ == "__main__":
    main()
