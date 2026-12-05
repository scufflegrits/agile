#!/usr/bin/env python3
"""Build a lightweight, standalone trail map from the editable fragment."""

import argparse
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o", "--output", type=Path, default=HERE / "build-trail-map.html",
        help="output HTML file (default: trail/build-trail-map.html)",
    )
    args = parser.parse_args()
    fragment = (HERE / "trail-map-fragment.html").read_text(encoding="utf-8")
    document = (
        "<!doctype html>\n"
        '<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>Build 5.1 trail map</title>\n'
        '<style>html{color-scheme:light dark}body{margin:0;padding:16px;'
        'background:light-dark(#fff,#181818)}</style>\n'
        "</head>\n<body>\n"
        + fragment
        + "\n</body>\n</html>\n"
    )
    args.output.write_text(document, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
