#!/usr/bin/env python3
"""Build the cat site: scans photos/, generates pages into site/."""

import html
import random
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "photos"
TEMPLATES = ROOT / "src" / "templates"
OUT = ROOT / "site"

THUMB_MAX = 500  # px, longest side

# Per-cat details. Keys are the folder names under photos/.
# Adding a new folder under photos/ creates a page even without an entry here.
CATS = {
    "sadie": {
        "name": "Sadie",
        "description": "TODO: describe Sadie",
        "youtube": [],  # YouTube video IDs, e.g. ["dQw4w9WgXcQ"]
    },
    "hope": {
        "name": "Hope",
        "description": "TODO: describe Hope",
        "youtube": [],
    },
}

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def discover_cats():
    cats = {}
    for folder in sorted(PHOTOS.iterdir()):
        if not folder.is_dir():
            continue
        photos = sorted(
            f for f in folder.iterdir() if f.suffix.lower() in IMAGE_EXTS
        )
        if not photos:
            continue
        info = CATS.get(folder.name, {})
        cats[folder.name] = {
            "name": info.get("name", folder.name.title()),
            "description": info.get("description", ""),
            "youtube": info.get("youtube", []),
            "photos": photos,
        }
    return cats


def process_photos(slug, photos):
    """Copy originals and generate thumbnails. Returns list of (orig, thumb) paths relative to site/."""
    out_dir = OUT / "images" / slug
    thumb_dir = out_dir / "thumbs"
    out_dir.mkdir(parents=True)
    thumb_dir.mkdir()

    pairs = []
    for photo in photos:
        orig = out_dir / photo.name
        shutil.copy2(photo, orig)

        thumb = thumb_dir / f"{photo.stem}.jpg"
        with Image.open(photo) as im:
            im.thumbnail((THUMB_MAX, THUMB_MAX))
            im.convert("RGB").save(thumb, "JPEG", quality=85)
        pairs.append((f"images/{slug}/{photo.name}", f"images/{slug}/thumbs/{thumb.name}"))
    return pairs


def gallery_html(pairs, prefix):
    items = [
        f'            <a href="{prefix}{orig}"><img src="{prefix}{thumb}" loading="lazy" alt=""></a>'
        for orig, thumb in pairs
    ]
    return "\n".join(items)


def videos_html(video_ids, cat_name):
    if not video_ids:
        return ""
    embeds = "\n".join(
        f'            <iframe src="https://www.youtube.com/embed/{vid}" '
        f'title="{cat_name} video" allowfullscreen></iframe>'
        for vid in video_ids
    )
    return (
        '        <section class="videos">\n'
        f"            <h2>{cat_name} on YouTube</h2>\n"
        '            <div class="video-grid">\n'
        f"{embeds}\n"
        "            </div>\n"
        "        </section>"
    )


def render(template_name, **values):
    text = (TEMPLATES / template_name).read_text()
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy2(ROOT / "src" / "styles.css", OUT / "styles.css")

    cats = discover_cats()
    cards = []

    for slug, cat in cats.items():
        pairs = process_photos(slug, cat["photos"])
        name = html.escape(cat["name"])

        page = render(
            "cat.html",
            catName=name,
            description=html.escape(cat["description"]),
            gallery=gallery_html(pairs, "../"),
            videos=videos_html(cat["youtube"], name),
        )
        page_dir = OUT / slug
        page_dir.mkdir()
        (page_dir / "index.html").write_text(page)

        featured = random.choice(pairs)[1]
        cards.append(
            f'            <a class="cat-card" href="{slug}/">'
            f'<img src="{featured}" alt="{name}">'
            f"<span>{name}</span></a>"
        )
        print(f"{name}: {len(pairs)} photos, {len(cat['youtube'])} videos")

    index = render("index.html", cards="\n".join(cards))
    (OUT / "index.html").write_text(index)
    print(f"Done -> {OUT}")


if __name__ == "__main__":
    main()
