# Chuckle Street

Flat-vector, silent slapstick cartoons, drawn and animated entirely in Python. First series: **Mr. Bowly**
(with Pidge the pigeon and Biscuit the sausage dog).

- `engine/` - drawing (toon), character rigs, sets, the director (timelines, camera, parallel render, mix),
  reusable comedy actions and synthesised cartoon sound effects.
- `episodes/` - one script per episode.
- `assets/` - the Anton font (OFL) and a CC0 sound-effect library (see `assets/audio/LICENSES.md`).

## Render

Episodes are rendered on GitHub Actions: **Actions -> Render episode -> Run workflow**, enter the episode file
(e.g. `s01e04_the_peel.py`), then download the MP4 from the run's artifacts.

Locally (heavy - uses every CPU core for ~10-15 min):

```
pip install -r requirements.txt     # plus ffmpeg on PATH
cd episodes
python s01e04_the_peel.py --beats   # beat sheet + running time (instant)
python s01e04_the_peel.py --stills 12.5,40   # a few preview frames
python s01e04_the_peel.py           # full render -> out/
```
