"""Hash only the allocated resource standard, generated page and facts. Read only."""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(root, relative):
    path = root / relative
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"{relative}: expected a regular file without symbolic links")
    data = path.read_bytes()
    if not data.strip():
        raise ValueError(f"{relative}: empty candidate file")
    return hashlib.sha256(data).hexdigest()


def snapshots(slugs, root=ROOT):
    if not slugs or len(slugs) != len(set(slugs)) or any(
        not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) for slug in slugs
    ):
        raise ValueError("supply unique, lowercase resource slugs")
    return [
        {
            "slug": slug,
            "standard": digest(root, f"architecture/standards/{slug}.yaml"),
            "page": digest(root, f"architecture/standards/{slug}.md"),
            "facts": digest(root, f"sources/claims/{slug}.yaml"),
        }
        for slug in slugs
    ]


if __name__ == "__main__":
    try:
        print(json.dumps(snapshots(sys.argv[1:]), separators=(",", ":")))
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
