# detect-faces

Scan a macOS Photos library for photos that contain at least one detected
face, using Apple's built-in Vision framework (fast, hardware-accelerated,
runs entirely on your Mac — no external models to download).

This does **face detection** only ("is there a face here"), not
recognition/identification. It's meant to pre-sort a huge library down to
just the photos worth reviewing/naming in Photos, instead of scrolling
through everything.

It does not depend on Photos, `mediaanalysisd`, or `dasd`, so it's
unaffected by whatever has been blocking background analysis.

## Requirements

- macOS (uses the Vision, Quartz, and Foundation frameworks via `pyobjc`)
- [uv](https://docs.astral.sh/uv/)

## Setup

```
uv sync
```

## Configure the library path

The folder to scan is hardcoded in [app.py](app.py) as
`PHOTOS_LIBRARY_ROOT`. It must point at the `originals` subfolder inside
your `.photoslibrary` package — that's where the actual image files live,
named by internal UUID (not their original filenames — that's normal):

```python
PHOTOS_LIBRARY_ROOT = Path(
    "/Volumes/YourSSD/Photos Library.photoslibrary/originals"
)
```

You can find this path from Finder by right-clicking the library file and
choosing "Show Package Contents", or reference it directly in Terminal
(Terminal doesn't need the Finder trick).

## Run

```
make run
```

or directly:

```
uv run python app.py [copy_destination_folder]
```

- No arguments: just scans and reports.
- Optional argument: a folder to copy every photo with a detected face
  into (flat, no subfolders), so you end up with a small, plain,
  importable set of just the photos worth naming in Photos.

## Output

- Prints progress as it scans.
- Writes `photos_with_faces.txt` (in the current folder) listing the full
  original path of every image with at least one face.
- Reruns are resumable: paths already recorded in `photos_with_faces.txt`
  are skipped.

## Development

```
make lint    # ruff, flake8, isort, mypy, bandit, pip-audit
make test    # pytest with coverage
```
