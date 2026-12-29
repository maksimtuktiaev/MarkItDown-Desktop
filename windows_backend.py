"""Local MarkItDown conversion engine for the WinForms application."""

import argparse
from pathlib import Path
import sys

from markitdown import MarkItDown


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    arguments = parser.parse_args()
    try:
        markdown = MarkItDown().convert_local(str(arguments.source)).markdown
        arguments.output.write_text(markdown or "", encoding="utf-8")
    except Exception as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
