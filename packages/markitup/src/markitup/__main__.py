# SPDX-FileCopyrightText: 2024-present WorkBuddy
#
# SPDX-License-Identifier: MIT
"""
markitup CLI entry point
Accessible via: python -m markitup
"""
import argparse
import sys
import os
from textwrap import dedent
from pathlib import Path

from .__about__ import __version__
from ._markitup import MarkItUp, OUTPUT_FORMATS


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown to various document formats.",
        prog="markitup",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        usage=dedent("""
            SYNTAX:

                markitup <INPUT_FILE> -f <FORMAT> [-o OUTPUT_FILE]
                markitup <INPUT_FILE> --format <FORMAT> --output <OUTPUT_FILE>
                markitup <INPUT_FILE> -f html -o output.html
                markitup <INPUT_FILE> -f pdf -o output.pdf

            SUPPORTED FORMATS:
                html    - HTML webpage
                pdf     - PDF document
                docx    - Word document
                pptx    - PowerPoint presentation
                xlsx    - Excel spreadsheet
                png     - PNG image
                jpg     - JPEG image

            EXAMPLES:

                markitup readme.md -f html -o readme.html
                markitup readme.md -f pdf -o readme.pdf
                markitup readme.md -f docx -o readme.docx
                markitup readme.md -f pptx -o readme.pptx
                markitup readme.md -f xlsx -o readme.xlsx
                markitup readme.md -f png -o readme.png

                echo "# Hello" | markitup -f html
        """).strip(),
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="show the version number and exit",
    )

    parser.add_argument(
        "-f", "--format",
        dest="format",
        required=True,
        choices=list(OUTPUT_FORMATS.keys()),
        help="Output format",
    )

    parser.add_argument(
        "-o", "--output",
        dest="output",
        help="Output file path (default: stdout for HTML, or auto-generated)",
    )

    parser.add_argument(
        "-t", "--title",
        dest="title",
        help="Document title (overrides auto-detected title)",
    )

    parser.add_argument(
        "input",
        nargs="?",
        help="Input Markdown file (reads from stdin if not provided)",
    )

    args = parser.parse_args()

    # Get input
    if args.input:
        if not os.path.isfile(args.input):
            print(f"[ERROR] Input file not found: {args.input}", file=sys.stderr)
            sys.exit(1)
        with open(args.input, "r", encoding="utf-8") as f:
            markdown_text = f.read()
    else:
        # Read from stdin
        markdown_text = sys.stdin.read()

    # Initialize MarkItUp
    mu = MarkItUp()

    # Convert
    try:
        kwargs = {}
        if args.title:
            kwargs["title"] = args.title

        if args.output:
            mu.convert_file(
                input_path=args.input or "stdin",
                output_path=args.output,
                output_format=args.format,
                **kwargs,
            )
            print(f"[OK] Saved: {args.output}")
        else:
            # Output to stdout (only for HTML/text formats)
            if args.format == "html":
                result = mu.convert(markdown_text, args.format, **kwargs)
                sys.stdout.write(result.content)
            else:
                input_name = Path(args.input).stem if args.input else "output"
                auto_output = f"{input_name}.{args.format}"
                mu.convert_file(
                    input_path=args.input or "stdin",
                    output_path=auto_output,
                    output_format=args.format,
                    **kwargs,
                )
                print(f"[OK] Saved: {auto_output}")

    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
