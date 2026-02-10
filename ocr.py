#!/usr/bin/env python3

import argparse
import os
import json
from typing import Any, Dict, List

from PIL import Image, ImageDraw
import pytesseract
from pytesseract import Output


def ocr_image(image_path: str, lang: str) -> Dict[str, Any]:
    image = Image.open(image_path)

    full_text = pytesseract.image_to_string(image, lang=lang)
    data = pytesseract.image_to_data(image, lang=lang, output_type=Output.DICT)

    words: List[Dict[str, Any]] = []
    n = len(data.get("text", []))
    for i in range(n):
        text = (data["text"][i] or "").strip()
        if not text:
            continue

        conf_raw = data.get("conf", [None] * n)[i]
        try:
            conf = float(conf_raw)
        except (TypeError, ValueError):
            conf = None

        words.append(
            {
                "text": text,
                "conf": conf,
                "bbox": {
                    "left": int(data["left"][i]),
                    "top": int(data["top"][i]),
                    "width": int(data["width"][i]),
                    "height": int(data["height"][i]),
                },
                "page_num": int(data["page_num"][i]),
                "block_num": int(data["block_num"][i]),
                "par_num": int(data["par_num"][i]),
                "line_num": int(data["line_num"][i]),
                "word_num": int(data["word_num"][i]),
            }
        )

    return {"full_text": full_text, "words": words}


def annotate_image(image_path: str, words: List[Dict[str, Any]], output_path: str) -> None:
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    for w in words:
        bbox = w.get("bbox") or {}
        left = int(bbox.get("left", 0))
        top = int(bbox.get("top", 0))
        width = int(bbox.get("width", 0))
        height = int(bbox.get("height", 0))
        right = left + width
        bottom = top + height
        draw.rectangle([left, top, right, bottom], outline="red", width=2)

    image.save(output_path)


def default_output_paths(image_path: str) -> Dict[str, str]:
    base, _ext = os.path.splitext(image_path)
    return {
        "json": f"{base}.json",
        "image": f"{base}.annotated.png",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Minimal OCR CLI (Tesseract) that writes JSON and an annotated image")
    parser.add_argument("image", help="Path to an image (png/jpg)")
    parser.add_argument("--lang", default="por+eng", help="Tesseract language(s), e.g. por, eng, por+eng")
    parser.add_argument("--out-json", default=None, help="Output JSON path (default: <input>.json)")
    parser.add_argument(
        "--out-image",
        default=None,
        help="Output annotated image path (default: <input>.annotated.png)",
    )
    args = parser.parse_args()

    result = ocr_image(args.image, args.lang)

    defaults = default_output_paths(args.image)
    out_json = args.out_json or defaults["json"]
    out_image = args.out_image or defaults["image"]

    out_json_dir = os.path.dirname(out_json)
    if out_json_dir:
        os.makedirs(out_json_dir, exist_ok=True)

    out_image_dir = os.path.dirname(out_image)
    if out_image_dir:
        os.makedirs(out_image_dir, exist_ok=True)

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)

    annotate_image(args.image, result["words"], out_image)


if __name__ == "__main__":
    main()
