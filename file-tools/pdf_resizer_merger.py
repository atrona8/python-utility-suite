import argparse
from typing import List, Tuple
from pypdf import PdfReader, PdfWriter, Transformation


# Standard PDF page sizes (in points)
PAGE_FORMATS = {
    "A4": (595, 842),
    "A3": (842, 1191),
    "LETTER": (612, 792),
}


def resize_page(
    page,
    target_size: Tuple[float, float],
    keep_aspect_ratio: bool = True
):

    target_width, target_height = target_size

    current_width = float(page.mediabox.width)
    current_height = float(page.mediabox.height)

    scale_x = target_width / current_width
    scale_y = target_height / current_height

    if keep_aspect_ratio:
        scale_factor = min(scale_x, scale_y)
        transformation = Transformation().scale(scale_factor)
    else:
        transformation = Transformation().scale(scale_x, scale_y)

    page.add_transformation(transformation)
    page.mediabox.upper_right = (target_width, target_height)

    return page


def process_pdfs(
    input_files: List[str],
    output_file: str,
    format_name: str,
    keep_aspect_ratio: bool
) -> None:

    format_name = format_name.upper()

    if format_name not in PAGE_FORMATS:
        raise ValueError(
            f"Unsupported format '{format_name}'. "
            f"Available formats: {list(PAGE_FORMATS.keys())}"
        )

    target_size = PAGE_FORMATS[format_name]
    writer = PdfWriter()

    for file_path in input_files:
        try:
            reader = PdfReader(file_path)
        except Exception as e:
            print(f"Error reading file '{file_path}': {e}")
            continue

        for page in reader.pages:
            resized_page = resize_page(
                page,
                target_size,
                keep_aspect_ratio
            )
            writer.add_page(resized_page)

    with open(output_file, "wb") as output:
        writer.write(output)

    print("\n PDF successfully created")
    print(f"Output file : {output_file}")
    print(f"Target format : {format_name}")
    print(f"Keep aspect ratio : {keep_aspect_ratio}")


def main():
    parser = argparse.ArgumentParser(
        description="Resize and merge multiple PDF files."
    )

    parser.add_argument(
        "inputs",
        nargs="+",
        help="Input PDF files"
    )

    parser.add_argument(
        "-o", "--output",
        default="output.pdf",
        help="Output file name (default: output.pdf)"
    )

    parser.add_argument(
        "-f", "--format",
        default="A4",
        help="Target page format (A4, A3, LETTER)"
    )

    parser.add_argument(
        "--stretch",
        action="store_true",
        help="Stretch content to fill the page (may distort)"
    )

    args = parser.parse_args()

    process_pdfs(
        input_files=args.inputs,
        output_file=args.output,
        format_name=args.format,
        keep_aspect_ratio=not args.stretch
    )


if __name__ == "__main__":
    main()