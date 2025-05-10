# Minify, Compress, and Convert to Rust Static Files

This project provides a Python script to minify HTML, CSS, and JS files, gzip compress them, and convert the compressed content into Rust source files with static byte arrays. This is useful for serving static content directly from embedded devices in a Rust-based project.

## Prerequisites

Before using the script, you must install the required Python libraries. You can do this using the following command:

```bash
pip install htmlmin cssmin jsmin
```

The script requires the following Python modules:
- `htmlmin`: For minifying HTML files.
- `cssmin`: For minifying CSS files.
- `jsmin`: For minifying JavaScript files.
- `gzip`: For compressing files.

## Directory Structure

Here's the directory structure that will be created:

```
<project_root>/
│
├── generated/                  # Base directory for generated files
│   ├── html/                   # Contains minified HTML files
│   ├── css/                    # Contains minified CSS files
│   ├── js/                     # Contains minified JS files
│   ├── zip/                    # Contains gzipped minified files
│   └── rust/                   # Contains Rust source files (.rs) with static byte arrays
│
├── script.py                   # The Python script for minification, compression, and Rust conversion
└── input_files/                # Directory for your input HTML, CSS, and JS files
    ├── index.html              # Example HTML file
    ├── style.css               # Example CSS file
    └── script.js               # Example JS file
```

## Input Files

Place your input files (HTML, CSS, or JS) into the `input_files/` directory. You can specify one or more files to process when running the script.

Supported input file types:
- `.html` files for HTML content.
- `.css` files for CSS content.
- `.js` files for JavaScript content.

### Example:

```
input_files/
├── index.html
├── style.css
└── script.js
```

## Usage

### Running the Script

To run the script, use the following command in the terminal:

```bash
python script.py <input_files> [options]
```

Where:
- `<input_files>`: The paths to one or more input files (HTML, CSS, JS). You can specify multiple files separated by spaces.
- `--debug`: Enable debug mode for detailed output.
- `--purge`: Purge the 'generated' folder and all its contents (useful for cleaning up old files).

### Example:

```bash
python script.py input_files/index.html input_files/style.css input_files/script.js --debug
```

This will:
1. Minify the HTML, CSS, and JS files.
2. Gzip compress them.
3. Convert the compressed data into Rust static files.
4. Save the output in the `generated/` directory.

### Options:

- **--debug**: Prints debug information, including the first few lines of the minified content, gzipped data, and Rust source file.
- **--purge**: Deletes all files inside the `generated/` folder.

### Input Example:

```bash
python script.py input_files/index.html input_files/style.css input_files/script.js
```

This command will process the files in the `input_files/` directory and save the results in the `generated/` folder.

## Output Files

The output files will be generated in the following subdirectories inside `generated/`:

- **html/**: Minified HTML files.
- **css/**: Minified CSS files.
- **js/**: Minified JS files.
- **zip/**: Gzipped versions of the minified files.
- **rust/**: Rust source files containing static byte arrays representing the gzipped content.

### Example Output:

Given an input file `input_files/index.html`, the output will be:
1. A minified HTML file saved in `generated/html/index.min.html`.
2. A gzipped version of the minified HTML saved in `generated/zip/index.min.html.gz`.
3. A Rust source file saved in `generated/rust/index.rs` with the gzipped content as a static byte array.

### Rust File Example:

The generated Rust file will look like this:

```rust
pub static SITE: &[u8] = &[
    0x1f, 0x8b, 0x08, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0xff, 0x1f, 0x8b, 0x08, 0x00,
    // ... more bytes here ...
];
```

### Debug Mode Output:

When using the `--debug` option, the script will display:
1. The first 200 characters of the minified content.
2. The first 100 bytes of the gzipped content in hexadecimal.
3. The first 300 characters of the Rust source file.

### Example Debug Output:

```bash
Minification complete for input_files/index.html:
  Original size: 1024 bytes
  Minified size: 512 bytes
  Reduction: 50.00%
  Minified file saved as: generated/html/index.min.html

GZIP compression complete.
  Gzipped file saved as: generated/zip/index.min.html.gz

Rust file conversion complete.
  Rust file saved as: generated/rust/index.rs
```

## Purging Generated Files

You can delete all the files in the `generated/` folder by running the script with the `--purge` option:

```bash
python script.py --purge
```

This will prompt you for confirmation before deleting the folder contents.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
