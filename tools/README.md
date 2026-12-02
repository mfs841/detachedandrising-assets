# Tools

Scripts that build @detachedandrising carousels. Paths inside some scripts point at the session workspace they were written in; adjust before reuse.

| Script | What it does |
|---|---|
| `build_batch.js` | Renders every post in a batch JSON to 1080x1350 PNG slides (Playwright + Anton/Inter/Playfair from `@fontsource`), writes `post.json` per post and `manifest.json` per batch, and assigns time slots. Slide 1 uses a cover image when the post has `cover`. |
| `grade.py` | Turns a library frame into a 1080x880 cover: crop, upscale, contrast, warm tint for color frames, film grain. |
| `build_library.py`, `build_library2.py` | Download public-domain films from archive.org, pull a frame every 3 s, score for contrast/sharpness/mood, keep the best 70 per film, log sources. |
| `sheet.py` | Contact sheet of library frames with index numbers, for choosing covers. |
| `assign.py` | Maps post number to the chosen library frame and grades it into a cover. |
| `content/` | The copy for each batch (hooks, slides, standards, CTAs, captions). |

Setup: `npm i @fontsource/anton @fontsource/inter @fontsource/playfair-display playwright`, Python 3 with numpy + Pillow, ffmpeg.
