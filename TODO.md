- [x] create home page (src/templates/index.html)
- [x] create template for cat-specific pages (src/templates/cat.html)
- [x] create script that will process image files to create thumbnail versions (src/build.py)
- [x] create script that will generate cat pages from the templates and existing photos (src/build.py)
- [x] create github workflow to trigger regeneration of html (.github/workflows/deploy.yml)
- [ ] fill in cat descriptions + YouTube video IDs in CATS in src/build.py
- [ ] create GitHub repo, push, enable Pages (Settings → Pages → Source: GitHub Actions)

Note: build script is Python (src/build.py), not Node — this machine has no Node,
and GitHub Actions runners have Python preinstalled. Run locally with:

    python3 src/build.py
    cd site && python3 -m http.server 8000

---

The build script would:

Look inside photos/sadie/
Find all the images.
Look inside photos/hope/.
Find all those images.
Generate the Sadie page with a gallery containing all Sadie's photos.
Generate the Hope page.
Randomly select one photo from each cat for the home page.
Generate the home page.
Copy the photos and CSS into the final site.

---

github actions workflow:
You
 │
 ├── add photo to photos/sadie/
 │
 └── git push
          │
          ▼
   GitHub repository
          │
          ▼
   GitHub Actions
          │
          ├── run build.js
          ├── generate HTML
          └── publish site
          │
          ▼
     GitHub Pages


----

home page:

              My Cats

       ┌─────────────────┐    ┌─────────────────┐
       │                 │    │                 │
       │   random        │    │   random        │
       │   Sadie photo   │    │   Hope photo    │
       │                 │    │                 │
       └─────────────────┘    └─────────────────┘

             Sadie                 Hope
        [photo gallery]       [photo gallery]

          YouTube channel    YouTube channel

---

cat pages:

                 Sadie

        [large-ish gallery photos]

    ┌────────┐ ┌────────┐ ┌────────┐
    │        │ │        │ │        │
    │ photo  │ │ photo  │ │ photo  │
    │        │ │        │ │        │
    └────────┘ └────────┘ └────────┘

    ┌────────┐ ┌────────┐ ┌────────┐
    │        │ │        │ │        │
    │ photo  │ │ photo  │ │ photo  │
    │        │ │        │ │        │
    └────────┘ └────────┘ └────────┘

                 ...

             Sadie on YouTube

---
And the gallery can be responsive, so on a desktop you might get 4 or 5 columns, while on a phone you get 2.

---

# AI suggestion:

# Phase 1: Basic site shell

Create:

index.html
styles.css

This is the hand-written source/template version, not necessarily the final generated page. Make this a template so that the build script is the sole creator of the final html published site.

Get the visual structure right with placeholder images:

Home page
Sadie link
Hope link
Basic typography/layout
Responsive behavior

And then turn it into a template

Checkpoint: Open the HTML locally and see the basic site.


# Phase 2: Cat page template

Create something like:

src/
    templates/
        cat.html

The template should represent one cat page, with placeholders for:

Cat name
Gallery
YouTube URL
Home link

Conceptually:

<h1>{{catName}}</h1>

<div class="gallery">
    {{gallery}}
</div>

<a href="{{youtubeUrl}}">Watch {{catName}} on YouTube</a>

We don't need a templating framework for this. The build script can do simple substitutions.

Checkpoint: We can manually substitute values and see what a finished Sadie page should look like.



## Phase 3: Image processing

I'd make this a function inside the build process, rather than a standalone script.


<a href="images/sadie/original.jpg">
    <img src="images/sadie/large.jpg">
</a>

That gives you the nice behavior you want without making the browser download the enormous original just to display a small gallery image.

We can also generate actual thumbnails later if we want them.

Checkpoint: Run the image-processing code on a couple of photos and verify that the generated images look good.


## Phase 4: Build script

Then src/build.js ties everything together.

Something approximately like:

photos/
    sadie/
        IMG001.jpg
        IMG002.jpg
    hope/
        IMG003.jpg

             │
             ▼
        build.js
             │
       ┌─────┴─────┐
       ▼           ▼
   process       generate
   images          HTML
       │           │
       └─────┬─────┘
             ▼
           site/
             ├── index.html
             ├── sadie/
             │    └── index.html
             ├── hope/
             │    └── index.html
             ├── images/
             │    ├── sadie/
             │    └── hope/
             └── styles.css

The build script would:

Empty/recreate site/.
Copy styles.css.
Scan photos/sadie/.
Scan photos/hope/.
Generate the appropriately sized images.
Generate Sadie's HTML from the cat template.
Generate Hope's HTML from the same template.
Choose a random photo for Sadie.
Choose a random photo for Hope.
Generate site/index.html.

Checkpoint:

node src/build.js

then open:

site/index.html

and the entire site should work.




