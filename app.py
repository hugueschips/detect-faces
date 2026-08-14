"""
Scan a folder tree for photos that contain at least one detected face,
using Apple's built-in Vision framework (fast, hardware-accelerated,
runs entirely on your Mac, no external models to download).

This does FACE DETECTION only (finds "is there a face here"), not
recognition/identification — that's the point: it's cheap and fast,
and lets you pre-sort a huge library down to just the photos worth
reviewing/naming in Photos, instead of scrolling through everything.

It does NOT depend on Photos, mediaanalysisd, or dasd at all, so it's
unaffected by whatever has been blocking background analysis.

WORKS ON A macOS PHOTOS LIBRARY:
  The actual image files live inside the .photoslibrary package, in an
  "originals" subfolder, named by internal UUID (not their original
  filenames — that's normal). Point this script directly at that folder,
  e.g.:

      python3 find_faces.py "/Volumes/YourSSD/Photos Library.photoslibrary/originals"

  You can find this path from Finder by right-clicking the library file
  and choosing "Show Package Contents", or just reference it directly
  in Terminal as above (Terminal doesn't need the Finder trick).

Usage:
    python3 find_faces.py [copy_destination_folder]

  - The folder to scan is hardcoded below as PHOTOS_LIBRARY_ROOT.
  - First argument: optional. If given, every photo with a detected
    face is COPIED into this folder (flat, no subfolders), so you end
    up with a small, plain, importable set of just the photos worth
    naming in Photos.

Output:
    - Prints progress as it scans
    - Writes a text file "photos_with_faces.txt" (in the current folder)
      listing the full original path of every image with at least one face
"""

import os
import shutil
import sys
from pathlib import Path

import Foundation
import Quartz
import Vision
from tqdm import tqdm

PHOTOS_LIBRARY_ROOT = Path(
    "/Volumes/Phototheque SSD/Photothèque.photoslibrary/originals"
)

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".heic",
    ".heif",
}


def has_face(path: str) -> bool:
    url = Foundation.NSURL.fileURLWithPath_(path)
    ci_image = Quartz.CIImage.imageWithContentsOfURL_(url)
    if ci_image is None:
        return False
    handler = Vision.VNImageRequestHandler.alloc().initWithCIImage_options_(
        ci_image, None
    )
    request = Vision.VNDetectFaceRectanglesRequest.alloc().init()
    success, _error = handler.performRequests_error_([request], None)
    if not success:
        return False
    results = request.results()
    return results is not None and len(results) > 0


def collect_pending_images(root: Path, already_found: set[str]) -> list[str]:
    """Walk the tree once, reporting live progress, and return the full
    paths of images not already recorded in a previous run."""
    pending: list[str] = []
    walk = tqdm(os.walk(root), desc="Counting pictures", unit="folder")
    for dirpath, _, filenames in walk:
        for filename in filenames:
            ext = Path(filename).suffix.lower()
            if ext not in IMAGE_EXTENSIONS:
                continue
            full_path = os.path.join(dirpath, filename)
            if full_path in already_found:
                continue
            pending.append(full_path)
        walk.set_postfix(found=len(pending))
    return pending


def unique_destination(dest_folder: Path, filename: str) -> Path:
    """Avoid clobbering files that share a name (UUID collisions are rare
    but extensions/case can still collide across subfolders)."""
    candidate = dest_folder / filename
    if not candidate.exists():
        return candidate
    stem, ext = os.path.splitext(filename)
    i = 1
    while True:
        candidate = dest_folder / f"{stem}_{i}{ext}"
        if not candidate.exists():
            return candidate
        i += 1


def main():
    root = PHOTOS_LIBRARY_ROOT
    if not root.exists():
        print(f"Path not found: {root}")
        sys.exit(1)

    copy_dest = None
    if len(sys.argv) >= 2:
        copy_dest = Path(sys.argv[1])
        copy_dest.mkdir(parents=True, exist_ok=True)

    output_file = Path("photos_with_faces.txt")

    # Resume support: skip files already recorded from a previous run.
    already_found = set()
    if output_file.exists():
        already_found = set(output_file.read_text().splitlines())
        print(f"Resuming — {len(already_found)} matches already recorded.")

    pending = collect_pending_images(root, already_found)
    total = len(pending)
    print(f"Found {total} new picture(s) to process.")

    scanned = 0
    matched = len(already_found)

    with open(output_file, "a") as out:
        progress = tqdm(pending, desc="Processing pictures", unit="photo")
        for full_path in progress:
            scanned += 1
            filename = os.path.basename(full_path)
            try:
                if has_face(full_path):
                    matched += 1
                    out.write(full_path + "\n")
                    out.flush()
                    if copy_dest is not None:
                        dest = unique_destination(copy_dest, filename)
                        # copyfile (not copy2) - copy2 propagates st_flags via
                        # chflags, which carries Photos' uchg (user-immutable)
                        # flag onto the copy and then blocks even xattr/rm on
                        # the destination file.
                        shutil.copyfile(full_path, dest)
            except Exception as e:  # noqa: BLE001 - one bad file shouldn't abort the whole scan
                tqdm.write(f"Skipped (error): {full_path} ({e})")

            progress.set_postfix(faces=matched)

    print(f"Done. Scanned {scanned} new images this run.")
    print(f"Total photos with at least one face: {matched}")
    print(f"List saved to: {output_file.resolve()}")
    if copy_dest is not None:
        print(f"Matching photos copied to: {copy_dest.resolve()}")


if __name__ == "__main__":
    main()
