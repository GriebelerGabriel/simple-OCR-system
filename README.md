# Simple OCR System (Minimal)

Minimal OCR command-line tool that extracts:

- Full text
- Word-level bounding boxes + confidence

It uses **Tesseract OCR** via `pytesseract`.

## What this project does

Given an input image (PNG/JPG), the script runs OCR using Tesseract and produces two artifacts:

- A JSON file with:
  - The full recognized text
  - A list of recognized words with bounding boxes and confidence
- An annotated image where each recognized word is outlined with a red rectangle

This is meant to be a minimal, inspectable OCR pipeline so you can quickly:

- See what text Tesseract is actually producing
- Visualize which words were detected and where
- Use the JSON output as input to downstream automation (search, indexing, extraction)

## Flow (I/O)

1. **Input**: `path/to/image.png`
2. **OCR step**: `pytesseract.image_to_string(...)` + `pytesseract.image_to_data(...)`
3. **Output (JSON)**: `path/to/image.json`
4. **Output (Annotated image)**: `path/to/image.annotated.png`

## Requirements

- Linux
- Python 3
- System package: `tesseract-ocr`
- Language data: Portuguese + English (`por`, `eng`)

## Install

### 1) Install Tesseract

Ubuntu/Debian:

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-por
```

Notes:

- English (`eng`) is typically included with `tesseract-ocr`.
- If your distro splits it, install the English package too.

### 2) Install Python dependencies

```bash
pip install pillow pytesseract
```

## Usage

Run OCR on an image and generate:

- a JSON file with extracted text and word boxes
- an annotated image with bounding boxes

```bash
python3 ocr.py path/to/image.png
```

By default it creates:

- `path/to/image.json`
- `path/to/image.annotated.png`

Override languages:

```bash
python3 ocr.py path/to/image.png --lang por+eng
```

Override output paths:

```bash
python3 ocr.py path/to/image.png --out-json out/result.json --out-image out/annotated.png
```

## Output

The script writes a JSON object:

- `full_text`: entire recognized text
- `words`: list of words with:
  - `text`
  - `conf`
  - `bbox` (`left`, `top`, `width`, `height`)
  - `page_num`, `block_num`, `par_num`, `line_num`, `word_num`

The annotated image (`*.annotated.png`) contains a red rectangle for each item in `words[*].bbox`.
