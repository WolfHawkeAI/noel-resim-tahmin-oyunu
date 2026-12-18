# Gizli Resmi Tahmin Et

A one-screen Christmas guessing game for a group watching a projector. A random photo is hidden behind 24 numbered cards. Click a card to uncover that piece; **Resmi Göster** (on the gift tag) reveals the whole photo after a confirmation; **Yeni Resim** (on the parchment) starts a new round.

Static HTML/CSS/JS with no build step and no backend. Works from a web server or by opening `index.html` directly.

## Photos

Put photos (`.jpg`, `.jpeg`, `.png`, `.webp`) in `img/pics/`. Use lowercase ASCII names with hyphens, e.g. `galata-kulesi.webp`. Photos are never cropped; the grid adapts to each photo's shape. Every photo is shown once before any repeats; reloading the page starts over.

- **On nginx with autoindex** (below): new photos appear at the next **Yeni Resim**.
- **Opened from disk, or nginx without autoindex:** run an update script (below), then reload.

## Nginx

Upload the site files:

```sh
rsync -av --delete \
  --exclude .git --exclude tools --exclude img/avif \
  --exclude img/boxes.png --exclude img/gizli-resim.pptx \
  --exclude CLAUDE.md --exclude README.md \
  ./ user@server:/var/www/gizli-resim/
```

Server block:

```nginx
server {
    listen 80;
    server_name example.com;
    root /var/www/gizli-resim;
    index index.html;

    # Lets the game list img/pics/ so photos can be added without a script.
    location /img/pics/ {
        autoindex on;
        autoindex_format json;
    }
}
```

Without the `location` block the game still works, using `img/photos.js` instead.

## Tools

| Tool | Use |
| --- | --- |
| `tools/update-photos.sh` | macOS/Linux: rebuild `img/photos.js` from `img/pics/`.<br>`sh tools/update-photos.sh` |
| `tools/update-photos.ps1` | Windows: same thing.<br>`powershell -ExecutionPolicy Bypass -File tools\update-photos.ps1` |
| `tools/make-buttons.py` | Regenerate the button art (`img/buttons/`) and dialog font (`fonts/`). Edit the constants in the script to move or re-letter a button, run it, then paste the printed percentages into `styles.css`.<br>One-time setup: `python -m pip install fonttools brotli uharfbuzz`<br>Run: `python tools/make-buttons.py` |

Run an update script after adding or removing photos, unless nginx autoindex is on.

## License

The dialog and button lettering use [Itim](https://fonts.google.com/specimen/Itim), licensed under the SIL Open Font License (`fonts/OFL.txt`).
