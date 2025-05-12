#!/usr/bin/env python3
import sys
import os
import argparse
import gzip
import shutil

try:
    import htmlmin
    import cssmin
    import jsmin
except ImportError:
    print("Error: One or more required modules not found. Please install with 'pip install htmlmin cssmin jsmin'")
    sys.exit(1)


def get_unique_filepath(filepath):
    """
    If filepath already exists, append an incremental suffix until a unique name is found.
    E.g., mod.rs -> mod_1.rs -> mod_2.rs, etc.
    """
    if not os.path.exists(filepath):
        return filepath
    base, ext = os.path.splitext(filepath)
    i = 1
    new_filepath = f"{base}_{i}{ext}"
    while os.path.exists(new_filepath):
        i += 1
        new_filepath = f"{base}_{i}{ext}"
    return new_filepath


def purge_generated(base_dir):
    confirm = input("Are you sure? This will delete all data in generated. [y/N]: ")
    if confirm.lower() == "y":
        shutil.rmtree(base_dir)
        print("Purged generated directory.")
    else:
        print("Purge cancelled.")


def minify_html(content):
    return htmlmin.minify(content, remove_comments=True, remove_empty_space=True)


def minify_css(content):
    return cssmin.cssmin(content)


def minify_js(content):
    return jsmin.jsmin(content)


def gzip_dynamic(data, compresslevel=9):
    return gzip.compress(data, compresslevel=compresslevel)


def convert_to_rs_string(data, var_name, bytes_per_line=16):
    """
    Convert binary data into a Rust static byte array with the given variable name.
    """
    lines = []
    for i in range(0, len(data), bytes_per_line):
        chunk = data[i:i + bytes_per_line]
        hex_bytes = [f"0x{b:02x}" for b in chunk]
        line = "    " + ", ".join(hex_bytes) + ","
        lines.append(line)
    return f"pub static {var_name}: &[u8] = &[\n" + "\n".join(lines) + "\n];\n"


def main():
    parser = argparse.ArgumentParser(
        description="Minify HTML, CSS, and JS in a directory, gzip them, and convert to a Rust mod.rs file."
    )
    parser.add_argument(
        "input_dir", nargs='?', default=None,
        help="Path to input directory. Defaults to './input_files' within script root if not provided."
    )
    parser.add_argument("--debug", action="store_true", help="Enable debug mode for detailed outputs.")
    parser.add_argument("--purge", action="store_true", help="Purge the 'generated' folder and all its contents.")
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_output_dir = os.path.join(script_dir, "generated")
    html_dir = os.path.join(base_output_dir, "html")
    css_dir = os.path.join(base_output_dir, "css")
    js_dir = os.path.join(base_output_dir, "js")
    rust_dir = os.path.join(base_output_dir, "rust")

    if args.purge:
        purge_generated(base_output_dir)
        sys.exit(0)

    # Ensure output directories exist
    for d in (html_dir, css_dir, js_dir, rust_dir):
        os.makedirs(d, exist_ok=True)

    # Determine input directory
    if args.input_dir:
        input_dir = args.input_dir
    else:
        input_dir = os.path.join(script_dir, "input_files")
    if not os.path.isdir(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist.")
        sys.exit(1)

    # Asset processing map: extension -> (Rust var, minify function, output subdir, minified extension)
    assets = {
        '.html': ('HTML', minify_html, html_dir, '.min.html'),
        '.css':  ('CSS',  minify_css,  css_dir,  '.min.css'),
        '.js':   ('JAVA', minify_js,  js_dir,   '.min.js'),
    }

    definitions = []
    # Process each asset type
    for ext, (var_name, minify_fn, out_dir, out_ext) in assets.items():
        files = [f for f in os.listdir(input_dir) if f.lower().endswith(ext)]
        if not files:
            print(f"Warning: No '{ext}' files found in '{input_dir}'. Skipping.")
            continue
        filename = files[0]
        input_path = os.path.join(input_dir, filename)
        base_name = os.path.splitext(filename)[0]

        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
        original_size = len(content.encode('utf-8'))

        # Minify and write output file
        minified = minify_fn(content)
        minified_file = get_unique_filepath(os.path.join(out_dir, base_name + out_ext))
        with open(minified_file, 'w', encoding='utf-8') as f:
            f.write(minified)
        minified_size = len(minified.encode('utf-8'))
        reduction = (original_size - minified_size) / original_size * 100

        print(f"\nMinification complete for {filename}:")
        print(f"  Original size: {original_size} bytes")
        print(f"  Minified size: {minified_size} bytes")
        print(f"  Reduction: {reduction:.2f}%")
        print(f"  Minified file saved as: {minified_file}")

        if args.debug:
            print(f"\n[DEBUG] First 200 chars of minified: {minified[:200]}")

        # Gzip and convert to Rust static
        gzipped = gzip_dynamic(minified.encode('utf-8'))
        rs_def = convert_to_rs_string(gzipped, var_name)
        definitions.append(rs_def)

    if not definitions:
        print("No assets processed. Exiting.")
        sys.exit(0)

    # Write Rust module (mod.rs or mod_N.rs)
    rust_file = get_unique_filepath(os.path.join(rust_dir, 'mod.rs'))
    with open(rust_file, 'w', encoding='utf-8') as f:
        f.write('// Auto-generated; do not edit.\n\n')
        for d in definitions:
            f.write(d + '\n')

    print(f"\nRust module generated at: {rust_file}")

    if args.debug:
        print("\nVariables included:")
        for var_name, *_ in assets.values():
            print(f" - {var_name}")

if __name__ == "__main__":
    main()