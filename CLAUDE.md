# Gizli Resmi Tahmin Et

A one-screen Christmas guessing game for a large group watching a projector. A photo is hidden behind numbered red squares. Players call out squares, someone clicks them to uncover pieces, and the whole photo is revealed when the group thinks they know what it is.

The page is not built yet. Assets are in the repo. Build a static site: `index.html`, `styles.css`, and `game.js`. No framework, no build step, no server logic.

## Working rules

- Never commit, stage, or push. The owner reviews all code and commits it personally. Leave every change in the working tree.

## Where it runs

The same files must work in both places:

- **Hosted** as static files on the owner's nginx server.
- **Standalone**, by opening `index.html` straight from disk (`file://`).

So the site must be fully self-contained:

- No requests to anything outside the site's own folder at runtime: no CDNs, no Google Fonts links, no analytics.
- Classic `<script src="…">` tags only, no ES modules, since browsers block modules on `file://`. The one `fetch` allowed is the photo listing described under [Puzzle pool](#puzzle-pool), and it must fail quietly on `file://`.
- Relative paths only.

## Input

Mouse clicks only. No keyboard shortcuts, no touch-specific handling, no fullscreen toggle.

## Browser tab

- Title: `Gizli Resmi Tahmin Et! - Noel Oyunu`
- Favicon: `favicon.svg` (same artwork as `favicon.png`). It is a gold picture frame with a Christmas tree on `#AA1B17`, the red of the cover squares.

## Page

The whole page is one stage locked to the background image's aspect ratio, 1536×1024 (3:2). Center the stage in the window and scale it to fit. Every overlay is a percentage of that stage, so the board, the buttons, and the dialog stay glued to the artwork when the window changes size.

`img/arkaplan.jpg` is the background and covers the stage completely.

The painted scene already contains the title, the instructions, the snowman, the signpost, and the gift tag. Do not redraw those. Put only the playfield, the two buttons, and the confirmation dialog on top.

### Playfield

The hidden photo and its covers occupy the painted red cards in the middle of the background:

- left: 22.1354%
- top: 21.7773%
- width: 57.2917%
- height: 53.5156%

Those percentages are the outer rim of the painted card block, measured in the background as stage pixels x 340–1220, y 223–771. That is a few pixels larger than the crop saved as `img/covers/board.png` (source pixels x=345, y=224, 874×544). The first version used the crop's numbers (22.46%, 21.88%, 56.90%, 53.13%), which left slivers of painted rim showing around an uncovered photo.

**Never crop a photo.** Show the whole photo inside that rectangle with `object-fit: contain`. Fill the leftover bars with a blurred, slightly darkened copy of the same photo, scaled to cover the rectangle, so the painted cards never show around the photo. The sharp, uncropped photo sits on top of that backdrop.

The cover squares sit on top of both and fill the whole rectangle, bars included.

### Buttons

Both labels are Turkish. Each button is built from SVG files whose lettering is converted to outlines (paths, no `<text>`, no font reference), so they render identically everywhere without loading a font.

Each button is two stacked SVGs with the same viewBox: a backing (`*-bg.svg`) and the lettering (`yeni-resim.svg`, `resmi-goster.svg`). They are separate so the hover glow can sit on the lettering alone. Each viewBox is in stage pixels of the 1536×1024 background and doubles as the button's placement box. The CSS percentages are that box divided by 1536 and 1024.

- The font is **Itim** (Google Fonts, SIL Open Font License), chosen to match the hand-lettered look of the painted text. It is used only when generating the SVGs. The page never loads it from Google.
- Letter each button in colors taken from the art around it so it blends into the painting rather than looking like a UI control.
- On hover, the lettering glows softly in the warm gold of the lit star at the top of the signpost (top right of the background). Sample the color from `img/arkaplan.jpg`. The glow is on the lettering, not on any backing shape. Show a pointer cursor.

Placement:

- **Yeni Resim** starts a new round. Center it on the small red star drawn on the parchment above the snowman (left side), at about 10.7% from the left and 34.4% from the top of the stage, and cover the star completely. This is not the gold star at the top of the signpost. The SVG includes a soft parchment-colored backing behind the lettering that hides the star.
- **Resmi Göster** uncovers the whole photo (after confirmation; see below). It covers the entire gift tag at the lower right, the tag that reads "Biraz Daha Açılıyor", centered at about 90% across and 86% down. The SVG draws a blank tag in the tag's paper color, shaped and tilted to match the painted one so the painted words are fully hidden, with "Resmi Göster" lettered on it along the same tilt.

Keep each label readable. Nudge the percentages in the browser until the star and the tag are fully covered and the playfield meets the edges of the painted cards.

### Confirmation dialog

Clicking **Resmi Göster** opens a modal dialog over the stage, sized and placed in stage percentages:

- Text: `Resmi tahmin ettin mi? Sonucu görmeye hazır mısın?`
- **Evet** (yes): uncovers the whole photo and closes the dialog.
- **Hayır** (no): closes the dialog and changes nothing.
- Clicking outside the dialog counts as **Hayır**.

The dialog buttons are rectangles with rounded corners matching the painted cover squares. **Evet** is red like the squares. **Hayır** is brown like the wood of the signposts. The dialog text and button labels use the same font as the buttons, bundled locally as a `.woff2` in `fonts/` together with its license file, so the dialog works offline. Do not link to Google Fonts.

If every square is already uncovered, **Resmi Göster** does nothing and no dialog opens.

## A round

1. Pick a photo at random from the puzzle pool, skipping any already served this cycle (see below).
2. When it has loaded, read its pixel size and choose the grid.
3. Cover it with squares. A click fades that one square out and removes it for the rest of the round. A fading square can't be clicked again.
4. **Resmi Göster**, once confirmed, fades out every remaining square together.
5. **Yeni Resim** picks another unserved photo and builds a new grid.

### No repeats until every photo has been shown

Every photo is used before any comes back:

- Keep a set of photo names already served in the current cycle. Pick at random only from photos not in that set.
- A photo counts as served once its round starts, meaning it loaded and its grid was built.
- When every photo in the current pool has been served, clear the set and start a new cycle.
- At the start of a new cycle, don't pick the photo that was just shown, so the same photo never appears twice in a row. Exceptions: a pool of exactly one photo, or when the photo just shown is the only one that still loads. Repeating it beats an error message.
- The pool can change between rounds (see [Puzzle pool](#puzzle-pool)). Compare against the current pool each time: a newly added photo is unserved, and names no longer in the pool no longer count toward finishing the cycle.
- A photo that fails to load is skipped for the rest of the cycle, so it can't block the cycle from finishing.
- The memory lives only in the page. Reloading the page, or opening it in another window, starts a fresh cycle.

Never show a new photo before its covers are in place. Keep the photo and its backdrop hidden until the photo has loaded and the grid is built.

There is no score, no win or loss state, no guess text box, no sound, and no sync between devices.

## Grid

Rows are always 4. Columns follow the photo's aspect ratio and never exceed 6:

```text
columns = clamp(round(4 × imageWidth / imageHeight), 1, 6)
```

A 3:2 photo lands on 6 columns. A nearly square photo such as `img/pics/tree.jpg` lands on 4. Anything wider than 3:2 stays at 6. Fewer columns means wider squares inside the same playfield rectangle.

Number the squares left to right, top to bottom, starting at 1.

## Cover squares

Cover backgrounds come from the painted cards, not from CSS.

- When the grid has 6 columns, use `img/covers/01.png` through `img/covers/24.png` in order. They are the 24 painted cards, already cut from the center of the original slide image (not in the repo).
- When the grid has fewer than 6 columns, slice `img/covers/board.png` into 4 rows and that many equal columns. Each square shows its slice. The printed numbers will be cut into wider pieces; that is expected.

`img/boxes.png` is only a reference for the card artwork. Do not use it in the page.

## Filenames

Every filename in the repo uses ASCII only: lowercase letters, digits, and hyphens, with no spaces, apostrophes, or Turkish characters. Name new assets and photos the same way. The site must still cope with a photo dropped in under any name, so always build image URLs with `encodeURIComponent`.

Moved and renamed from the original upload (some names also had typos fixed). All photos moved from `img/` to `img/pics/`; photos whose names were already ASCII kept them.

| Old | New |
| --- | --- |
| `img/Yusuf ve Meryem.webp` | `img/pics/yusuf-ve-meryem.webp` |
| `img/angel comıng to mary.webp` | `img/pics/angel-coming-to-mary.webp` |
| `img/baby jesus.webp` | `img/pics/baby-jesus.webp` |
| `img/bilgin adamlar.avif` | `img/pics/bilgin-adamlar.webp` (original: `img/avif/bilgin-adamlar.avif`) |
| `img/cappadocıa.webp` | `img/pics/cappadocia.webp` |
| `img/efes kütüphane.webp` | `img/pics/efes-kutuphane.webp` |
| `img/galata kulesi.webp` | `img/pics/galata-kulesi.webp` |
| `img/gizli resim.pptx` | `img/gizli-resim.pptx` |
| `img/joseph's dream.webp` | `img/pics/josephs-dream.webp` |
| `img/kar küresi.webp` | `img/pics/kar-kuresi.webp` |
| `img/kardan adam.webp` | `img/pics/kardan-adam.webp` |
| `img/kız kalesi.webp` | `img/pics/kiz-kalesi.webp` |
| `img/nemrut daüı.webp` | `img/pics/nemrut-dagi.webp` |
| `img/noel çanı.webp` | `img/pics/noel-cani.webp` |
| `img/pamukkale.avif` | `img/pics/pamukkale.webp` (original: `img/avif/pamukkale.avif`) |
| `img/safranbolu evleri.jpg` | `img/pics/safranbolu-evleri.jpg` |
| `img/star of bethlehem.webp` | `img/pics/star-of-bethlehem.webp` |
| `img/star.avif` | `img/pics/star.webp` (original: `img/avif/star.avif`) |
| `img/sürmela.jpg` | `img/pics/sumela.jpg` |
| `img/to bethlehem.webp` | `img/pics/to-bethlehem.webp` |
| `img/çoban.jpg` | `img/pics/coban.jpg` |

## Puzzle pool

The puzzle photos live in `img/pics/`, and only there. The owner adds and removes photos by dropping files into that folder or deleting them. The site must pick up the change without code edits. Do not hard-code the photo list in `game.js`.

### What counts as a photo

Every file directly in `img/pics/` (not in subfolders) with extension `.jpg`, `.jpeg`, `.png`, or `.webp`, matched case-insensitively. Ignore everything else, plus:

- names starting with `.`, such as `.DS_Store` and the `._photo.jpg` files macOS leaves on shared drives. nginx's autoindex never lists these either.
- names containing control characters.

The pool currently has 29 photos (24 WebP, 5 JPG).

AVIF is not supported. The three AVIF photos were converted to WebP in `img/pics/`. Their originals are archived in `img/avif/`, which the page never uses.

User-added files may have spaces or non-ASCII names. Always build URLs with `encodeURIComponent`.

### How the browser finds them

A browser cannot list a folder by itself, so use two sources, in this order:

1. **nginx directory listing (hosted).** `fetch('img/pics/', { cache: 'no-store' })` and read nginx's JSON autoindex: an array of `{ "name", "type", … }` entries. Keep `type: "file"` entries that pass the filter above. Fetch the listing on page load and again on every **Yeni Resim**, so a photo added on the server shows up at the next round with no reload. If a refresh fails, keep the last good list.
2. **Manifest fallback (standalone, or nginx without autoindex).** If the fetch fails or doesn't return valid JSON, which always happens on `file://`, use `img/photos.js`. It is loaded with a plain `<script>` tag before `game.js` and sets `window.PUZZLE_PHOTOS = [ "filename", … ]`, with names relative to `img/pics/`. Apply the same filter to it.

The manifest is generated, not hand-edited. Two scripts do the same job: they scan `img/pics/` with the same filter, sort the names, and rewrite `img/photos.js`.

- `tools/update-photos.ps1` for Windows (PowerShell)
- `tools/update-photos.sh` for macOS and Linux (POSIX `sh`; no dependencies beyond what ships with the OS)

Both must produce byte-identical output for the same folder: UTF-8 without BOM, LF line endings, names sorted by code point, and JSON string escaping. They work from any current directory by locating the repo from the script's own path. Run one after adding or removing photos when the site will be used from disk.

If both sources come up empty, show a short Turkish message in the playfield instead of a grid.

### nginx configuration

The site is served as ordinary static files. Directory listing is turned on for `img/pics/` only. This is configuration, not backend code:

```nginx
location /img/pics/ {     # adjust the prefix if the site lives in a subpath
    autoindex on;
    autoindex_format json;
}
```

This makes the file names in `img/pics/` publicly listable. That's acceptable because they are the public puzzle photos. Leave autoindex off everywhere else.

The repo also holds files the page never loads: `.git/`, `tools/`, `img/avif/`, `img/boxes.png`, `img/gizli-resim.pptx`, `CLAUDE.md`. Either don't upload them, or deny them in nginx.

### What needs what

| Where | Photo added to or removed from `img/pics/` → visible after |
| --- | --- |
| nginx with the autoindex block | next **Yeni Resim**, or a reload |
| nginx without it | running an update script, uploading `img/photos.js`, then a reload |
| `file://` | running an update script, then a reload |

## Files

| Path | Role |
| --- | --- |
| `index.html`, `styles.css`, `game.js` | The site |
| `img/arkaplan.jpg` | Full-page background |
| `img/covers/01.png`–`24.png` | Cover faces for a 4×6 grid |
| `img/covers/board.png` | Full card block, sliced when the grid is narrower than 6 |
| `img/buttons/yeni-resim.svg`, `yeni-resim-bg.svg` | Yeni Resim: lettering, and the parchment patch that hides the star |
| `img/buttons/resmi-goster.svg`, `resmi-goster-bg.svg` | Resmi Göster: lettering, and the blank tag that hides the painted one |
| `fonts/itim.woff2`, `fonts/OFL.txt` | Itim, subset to Latin and Turkish, for the confirmation dialog, plus its license |
| `favicon.svg`, `favicon.png` | Tab icon |
| `img/pics/*.jpg`, `*.jpeg`, `*.png`, `*.webp` | Hidden photos (the puzzle pool) |
| `img/photos.js` | Generated photo manifest, the fallback when no directory listing is available |
| `img/avif/*.avif` | Archived AVIF originals of three photos; not used by the page |
| `img/boxes.png`, `img/gizli-resim.pptx` | Reference material; not used by the page |
| `tools/update-photos.ps1`, `tools/update-photos.sh` | Regenerate `img/photos.js` from the contents of `img/pics/` |
| `tools/make-buttons.py` | Regenerates `img/buttons/*.svg`, `fonts/itim.woff2` and `fonts/OFL.txt`, and prints the button percentages for `styles.css`. Output is byte-identical on rerun. Needs `pip install fonttools brotli uharfbuzz`; downloads Itim unless given `--font`/`--license`. Not part of the site. |
