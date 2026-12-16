# Gizli Resmi Tahmin Et

A one-screen Christmas guessing game. A group looks at the same page. A photo is hidden behind numbered red squares. Players click squares to uncover pieces, then reveal the whole photo when they think they know what it is.

The page is not built yet. Assets are in the repo. Build a static site: `index.html`, `styles.css`, and `game.js`. No framework, no build step, no server logic.

## Browser tab

- Title: `Gizli Resmi Tahmin Et! - Noel Oyunu`
- Favicon: `favicon.svg` (same artwork as `favicon.png`). It is a gold picture frame with a Christmas tree on `#AA1B17`, the red of the cover squares.

## Page

The whole page is one stage locked to the background image’s aspect ratio, 1536×1024 (3:2). Center the stage in the window and scale it to fit. Every overlay is a percentage of that stage, so the board and buttons stay glued to the artwork when the window changes size.

`img/arkaplan.jpg` is the background and covers the stage completely.

The painted scene already contains the title, the instructions, the snowman, the signpost, and the gift tag. Do not redraw those. Put only the playfield and the two buttons on top.

### Playfield

The hidden photo and its covers occupy the painted red cards in the middle of the background:

- left: 22.46%
- top: 21.88%
- width: 56.90%
- height: 53.13%

Those percentages match the crop saved as `img/covers/board.png` (source pixels x=345, y=224, 874×544).

The photo fills that rectangle (`object-fit: cover`) so none of the painted cards show around it. The cover squares sit on top of the photo and fill the same rectangle.

### Buttons

Both labels are Turkish.

- **Yeni Resim** starts a new round. Place it on the small red star drawn on the parchment above the snowman (left side), about 10% from the left and 34% from the top of the stage. This is not the gold star at the top of the signpost.
- **Resmi Göster** uncovers the whole photo. Place it on the gift tag at the lower right (the tag that reads “Biraz Daha Açılıyor”), about 90% across and 84% down. Tilt it slightly so it sits on the tag.

Keep each label readable and inside its painted spot. Nudge the percentages in the browser until they sit on the star and the tag, and until the playfield meets the edges of the painted cards.

## A round

1. Pick a photo at random from the puzzle pool.
2. When it has loaded, read its pixel size and choose the grid.
3. Cover it with squares. A click removes that one square for the rest of the round.
4. **Resmi Göster** removes every remaining square.
5. **Yeni Resim** picks another photo and builds a new grid. The same photo may come up again.

There is no score, no win or loss state, no guess text box, no sound, and no sync between devices.

## Grid

Rows are always 4. Columns follow the photo’s aspect ratio and never exceed 6:

```text
columns = clamp(round(4 × imageWidth / imageHeight), 1, 6)
```

A 3:2 photo lands on 6 columns. A nearly square photo such as `img/tree.jpg` lands on 4. Anything wider than 3:2 stays at 6. Fewer columns means wider squares inside the same playfield rectangle.

Number the squares left to right, top to bottom, starting at 1.

## Cover squares

Cover backgrounds come from the painted cards, not from CSS.

- When the grid has 6 columns, use `img/covers/01.png` through `img/covers/24.png` in order. They are the 24 painted cards, already cut from the center of `ppt fırst.jpg`.
- When the grid has fewer than 6 columns, slice `img/covers/board.png` into 4 rows and that many equal columns. Each square shows its slice. The printed numbers will be cut into wider pieces; that is expected.

`img/boxes.png` is only a reference for the card artwork. Do not use it in the page.

## Puzzle pool

List the puzzle filenames in `game.js`. The browser cannot list `img/` by itself. Encode filenames in URLs; several contain spaces or Turkish characters.

Use every image file directly in `img/` except:

- `arkaplan.jpg` — page background
- `boxes.png` — reference art
- `gizli resim.pptx` — not an image the browser can show

Do not use anything in `img/covers/`. Those are the hiding squares. JPG, WebP, and AVIF are all fine.

## Files

| Path | Role |
| --- | --- |
| `img/arkaplan.jpg` | Full-page background |
| `img/covers/01.png`–`24.png` | Cover faces for a 4×6 grid |
| `img/covers/board.png` | Full card block, sliced when the grid is narrower than 6 |
| `favicon.svg`, `favicon.png` | Tab icon |
| `img/*.jpg`, `img/*.webp`, `img/*.avif` | Hidden photos, excluding the files named above |
