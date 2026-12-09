# assets

Working folder for files the code generates on your own machine. Nothing here is needed
to view the website (that lives in `docs/`), so these files are not committed.

| Folder | Holds | Made by |
|---|---|---|
| `audio/` | the tones, chords and guitar sounds each lesson plays | `python render.py ...` (created automatically) |
| `narration/` | cleaned, aligned voice clips and `manifest.json` | `python tools/prepare_narration.py` |

Both are listed in `.gitignore`. The narration is your own voice, so it stays out of the public repo.
