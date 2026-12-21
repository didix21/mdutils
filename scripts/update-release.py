#!/usr/bin/env python
"""Set the package version for a release.

The version lives only in ``pyproject.toml``; the Sphinx docs read it from there. The changelog generator config
gets the release tag.

Usage::

    ./scripts/update-release.py -v v1.5.0
"""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = re.compile(r"\d+\.\d+\.\d+")


def replace_once(file: Path, pattern: str, new_value: str) -> None:
    content = file.read_text(encoding="utf-8")
    new_content, count = re.subn(pattern, new_value, content, count=1, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"Could not find {pattern!r} in {file}")
    file.write_text(new_content, encoding="utf-8")


def update_pyproject(version: str) -> None:
    replace_once(ROOT / "pyproject.toml", r'^version = "[^"]*"$', f'version = "{version}"')


def update_changelog_generator(version: str) -> None:
    replace_once(ROOT / ".github_changelog_generator", r"^future-release=v\S*$", f"future-release=v{version}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-v", "--version", required=True, help="release version or tag, e.g. v1.5.0 or 1.5.0")
    version = parser.parse_args().version.removeprefix("v")
    if not VERSION.fullmatch(version):
        parser.error(f"version must look like 1.5.0 or v1.5.0, got {version!r}")

    update_pyproject(version)
    update_changelog_generator(version)


if __name__ == "__main__":
    main()
