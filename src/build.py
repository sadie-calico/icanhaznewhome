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
        "description": (
            "Sadie is a very affectionate, talkative six-year-old who adores "
            "people — she'll sit on your lap or curl up on the pillow next to "
            "you, and she's great with kids too. She's clever and "
            "food-motivated, so teaching her to come when called should be "
            "easy. She has a dominant streak with other animals, so she'd be "
            "happiest as your only pet or with a companion who won't be pushed "
            "around. She's spayed, healthy, and indoor-only; her vaccinations "
            "just need updating."
        ),
        "youtube": [],  # YouTube video IDs, e.g. ["dQw4w9WgXcQ"]
    },
    "hope": {
        "name": "Hope",
        "description": (
            "Hope is a warm but independent six-year-old who shows affection "
            "by keeping you company — she'll happily hang out nearby and "
            "loves being talked to. She enjoys petting on her own terms and "
            "tolerates being picked up, though she'd rather keep her feet on "
            "the ground. She's fine with kids and other animals who respect "
            "her space, and she'd probably blossom in a calm home where she "
            "has quiet spots to herself. She's spayed, healthy, and "
            "indoor-only; her vaccinations will need updating."
        ),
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


def gallery_html(pairs, prefix, cat_name):
    items = [
        f'            <a href="{prefix}{orig}"><img src="{prefix}{thumb}" loading="lazy" alt="{cat_name}"></a>'
        for orig, thumb in pairs
    ]
    return "\n".join(items)


def videos_html(video_ids, cat_name):
    if not video_ids:
        return ""
    embeds = "\n".join(
        f'            <iframe src="https://www.youtube.com/embed/{vid}" '
        f'title="{cat_name} video" loading="lazy" '
        f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; '
        f'gyroscope; picture-in-picture" allowfullscreen></iframe>'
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
            gallery=gallery_html(pairs, "../", name),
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

    contact_dir = OUT / "contact"
    contact_dir.mkdir()
    (contact_dir / "index.html").write_text(render("contact.html"))

    print(f"Done -> {OUT}")


if __name__ == "__main__":
    main()
