"""Simple CLI wrapper for taTools.utils.uasset_info

Usage:
  python -m taTools.scripts.uasset_info_cli <file_or_dir> [...]
"""
import sys
from pathlib import Path

from taTools.utils.uasset_info import get_uasset_info, pretty_print


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("Usage: uasset_info_cli <file_or-dir> [more...]")
        return 2

    files = []
    for p in argv:
        p = Path(p)
        if p.is_dir():
            for f in p.rglob('*.uasset'):
                files.append(str(f))
        else:
            files.append(str(p))

    for f in files:
        info = get_uasset_info(f)
        pretty_print(info)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
