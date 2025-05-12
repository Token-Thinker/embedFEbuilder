# Minify, Compress, and Embed Static Files in Rust

This repository provides a Python script (`convert.py`) to:

1. **Minify** HTML, CSS, and JS files
2. **Gzip** the minified content (in-memory)
3. **Generate** a Rust module (`mod.rs`) containing the compressed data as static byte arrays

This workflow is ideal for serving static assets directly from embedded or bare-metal Rust applications.

---

## 📦 Prerequisites

* **Python 3.6+**
* Python packages:

  ```bash
  pip install htmlmin cssmin jsmin
  ```

| Module    | Purpose                                  |
| --------- | ---------------------------------------- |
| `htmlmin` | HTML minification                        |
| `cssmin`  | CSS minification                         |
| `jsmin`   | JavaScript minification                  |
| `gzip`    | In-memory compression for Rust embedding |

---

## 📁 Project Layout

```
<project_root>/
├── convert.py        # Main script
├── input_files/             # Default source directory
│   ├── index.html
│   ├── style.css
│   └── script.js
└── generated/               # Auto-generated output
    ├── html/                # *.min.html
    ├── css/                 # *.min.css
    ├── js/                  # *.min.js
    └── rust/                # mod.rs (or mod_N.rs)
```

* \`\`: Place your `.html`, `.css`, and `.js` here (or specify a different folder).
* \`\`: Populated by the script. Do not edit manually.

---

## 🚀 Usage

```bash
# Make executable (optional)
chmod +x convert.py

# Run against default `input_files/`
./convert.py [--debug]

# Specify a custom input directory
./convert.py path/to/my_assets/ [--debug]

# Purge all generated output (with confirmation)
./convert.py --purge
```

**Options:**

* `--debug`    – Prints sizes, reduction stats, and previews of minified & gzipped data
* `--purge`    – Deletes the entire `generated/` folder after confirmation

When run normally, the script will:

1. Minify each `.html`, `.css`, and `.js` file in the input directory
2. Save minified files under `generated/html/`, `generated/css/`, and `generated/js/`
3. Compress each minified file in-memory
4. Bundle all compressed assets into a single Rust module (`mod.rs`) in `generated/rust/`

---

## 🦀 Rust Integration

Include the generated `mod.rs` in your Rust project:

```rust
mod assets;

fn serve_static(path: &str) -> &'static [u8] {
    match path {
        "/"       => assets::HTML,
        "/style"  => assets::CSS,
        "/script" => assets::JAVA,
        _          => &[],
    }
}
```

Adjust routing or file names as needed.

---

## 📄 License

This project is released under the **MIT License**. See [LICENSE](LICENSE) for details.
