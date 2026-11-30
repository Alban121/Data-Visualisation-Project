"""Download the Stack Overflow Developer Survey files into data/.

Run once after cloning:

    uv run python get_data.py            # 2026 and 2025
    uv run python get_data.py --year 2026

The files are stored with Git LFS in the official archive (StackExchange/Survey on GitHub).
They must be downloaded from media.githubusercontent.com: the "raw" link only returns a small
pointer file, not the data. Files already present are not downloaded again.
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

BASE_URL = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive"
DATA_DIR = Path(__file__).resolve().parent / "data"

# year -> {local file name: remote file name}
FILES: dict[int, dict[str, str]] = {
    2026: {
        "survey_results_public.csv": "survey_results_public.csv",
        "survey_results_schema.csv": "survey_results_schema.csv",
    },
    2025: {
        "results.csv": "results.csv",
        "schema.csv": "schema.csv",
        "survey.pdf": "survey.pdf",  # 2025 questionnaire, to read the exact wording when harmonising
    },
}

LFS_POINTER_PREFIX = b"version https://git-lfs"


def download(url: str, target: Path) -> None:
    """Download url to target through a temporary file, so a failed download leaves nothing behind."""
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(url, timeout=120) as response, tmp.open("wb") as out:
        while chunk := response.read(1 << 20):
            out.write(chunk)
    with tmp.open("rb") as f:
        if f.read(len(LFS_POINTER_PREFIX)) == LFS_POINTER_PREFIX:
            tmp.unlink()
            raise RuntimeError(f"{url} returned a Git LFS pointer, not the data")
    tmp.replace(target)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--year", type=int, choices=sorted(FILES), action="append",
                        help="year to download (default: all)")
    parser.add_argument("--force", action="store_true", help="download again even if the file exists")
    args = parser.parse_args(argv)

    for year in args.year or sorted(FILES, reverse=True):
        for local_name, remote_name in FILES[year].items():
            target = DATA_DIR / str(year) / local_name
            if target.exists() and not args.force:
                print(f"[ok]   {target.relative_to(DATA_DIR.parent)} already present")
                continue
            url = f"{BASE_URL}/{year}/{remote_name}"
            print(f"[get]  {url}")
            download(url, target)
            size_mb = target.stat().st_size / 1e6
            print(f"[done] {target.relative_to(DATA_DIR.parent)} ({size_mb:.0f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
