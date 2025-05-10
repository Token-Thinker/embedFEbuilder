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
    confirm = input("Are you sure, this will delete all data in generated? [y/N]: ")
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


def convert_to_rs_string(data, var_name="SITE", bytes_per_line=16):
    lines = []
    for i in range(0, len(data), bytes_per_line):
        chunk = data[i:i + bytes_per_line]
        hex_bytes = [f"0x{b:02x}" for b in chunk]
        line = "    " + ", ".join(hex_bytes) + ","
        lines.append(line)
    rs_content = f"pub static {var_name}: &[u8] = &[\n" + "\n".join(lines) + "\n];\n"
    return rs_content


def main():
    parser = argparse.ArgumentParser(
        description="Minify HTML, CSS, and JS in a directory, gzip them, and convert to Rust .rs files. Use --purge to delete the generated folder."
    )
    parser.add_argument("input_dir", help="Path to the input directory containing HTML, CSS, or JS files.")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode for detailed conversion outputs.")
    parser.add_argument("--purge", action="store_true", help="Purge the 'generated' folder and all its contents.")
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_output_dir = os.path.join(script_dir, "generated")

    if args.purge:
        purge_generated(base_output_dir)
        sys.exit(0)

    input_dir = args.input_dir
    debug = args.debug

    if not os.path.isdir(input_dir):
        print(f"Error: '{input_dir}' is not a directory.")
        sys.exit(1)

    html_dir = os.path.join(base_output_dir, "html")
    css_dir = os.path.join(base_output_dir, "css")
    js_dir = os.path.join(base_output_dir, "js")
    zip_dir = os.path.join(base_output_dir, "zip")
    rust_dir = os.path.join(base_output_dir, "rust")
    for directory in (base_output_dir, html_dir, css_dir, js_dir, zip_dir, rust_dir):
        os.makedirs(directory, exist_ok=True)

    for root, _, files in os.walk(input_dir):
        for filename in files:
            if not filename.endswith(('.html', '.css', '.js')):
                continue

            input_file = os.path.join(root, filename)
            base_name, ext = os.path.splitext(filename)
            ext = ext.lower()
            var_name = base_name.upper().replace("-", "_")

            with open(input_file, "r", encoding="utf-8") as f:
                content = f.read()

            original_size = len(content.encode("utf-8"))

            # Determine minifier and output path
            if ext == ".html":
                minified_content = minify_html(content)
                minified_file = os.path.join(html_dir, base_name + ".min.html")
            elif ext == ".css":
                minified_content = minify_css(content)
                minified_file = os.path.join(css_dir, base_name + ".min.css")
            elif ext == ".js":
                minified_content = minify_js(content)
                minified_file = os.path.join(js_dir, base_name + ".min.js")
            else:
                continue

            minified_file = get_unique_filepath(minified_file)
            with open(minified_file, "w", encoding="utf-8") as f:
                f.write(minified_content)

            minified_size = len(minified_content.encode("utf-8"))
            reduction = (original_size - minified_size) / original_size * 100
            print(f"\nMinification complete for {filename}:")
            print(f"  Original size: {original_size} bytes")
            print(f"  Minified size: {minified_size} bytes")
            print(f"  Reduction: {reduction:.2f}%")
            print(f"  Minified file saved as: {minified_file}")

            if debug:
                print("\n[DEBUG] First 200 characters of minified content:")
                print(minified_content[:200])

            gzipped_bytes = gzip_dynamic(minified_content.encode("utf-8"))
            gz_ext = ext[1:]  # remove dot
            gzipped_file = os.path.join(zip_dir, base_name + f".min.{gz_ext}.gz")
            gzipped_file = get_unique_filepath(gzipped_file)
            with open(gzipped_file, "wb") as f:
                f.write(gzipped_bytes)

            print(f"\nGZIP compression complete.")
            print(f"  Gzipped file saved as: {gzipped_file}")

            if debug:
                print("\n[DEBUG] Gzipped data (first 100 bytes in hex):")
                print(gzipped_bytes[:100].hex())

            rs_string = convert_to_rs_string(gzipped_bytes, var_name=var_name)
            rs_file = os.path.join(rust_dir, base_name + ".rs")
            rs_file = get_unique_filepath(rs_file)
            with open(rs_file, "w", encoding="utf-8") as f:
                f.write(rs_string)

            print(f"\nRust file conversion complete.")
            print(f"  Rust file saved as: {rs_file}")

            if debug:
                print("\n[DEBUG] First 300 characters of Rust file content:")
                print(rs_string[:300])


if __name__ == "__main__":
    main()