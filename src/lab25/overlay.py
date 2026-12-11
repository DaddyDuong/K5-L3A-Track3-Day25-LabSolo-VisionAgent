"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    if box is None:
        return []
    x1, y1, x2, y2 = box
    return [
        int(round(x1 * img_w / 1000)),
        int(round(y1 * img_h / 1000)),
        int(round(x2 * img_w / 1000)),
        int(round(y2 * img_h / 1000)),
    ]


def _load_font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except (TypeError, ValueError, OSError):
        return ImageFont.load_default()


def _clamp_box(box: list[int], img_w: int, img_h: int) -> list[int]:
    x1, y1, x2, y2 = box
    x1, x2 = sorted((max(0, min(img_w, x1)), max(0, min(img_w, x2))))
    y1, y2 = sorted((max(0, min(img_h, y1)), max(0, min(img_h, y2))))
    return [x1, y1, x2, y2]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    image_path = Path(image_path)
    out_path = Path(out_path)
    with Image.open(image_path) as src:
        image = ImageOps.exif_transpose(src).convert("RGB")

    img_w, img_h = image.size
    draw = ImageDraw.Draw(image)
    thickness = max(3, round(min(img_w, img_h) / 200))
    font = _load_font(max(14, thickness * 6))
    pad = max(3, thickness)

    def draw_box(box, color, label: str) -> None:
        x1, y1, x2, y2 = _clamp_box(norm1000_to_pixels(box, img_w, img_h), img_w, img_h)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=thickness)

        tb = draw.textbbox((0, 0), label, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        tx = max(0, min(x1, img_w - tw - 2 * pad))
        ty = y1 - th - 2 * pad
        if ty < 0:
            ty = min(y1 + pad, max(0, img_h - th - 2 * pad))
        draw.rectangle([tx, ty, tx + tw + 2 * pad, ty + th + 2 * pad], fill=color)
        draw.text((tx + pad, ty + pad - tb[1]), label, fill=(255, 255, 255), font=font)

    if caption:
        tb = draw.textbbox((0, 0), caption, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        draw.rectangle([0, 0, tw + 2 * pad, th + 2 * pad], fill=(0, 0, 0))
        draw.text((pad, pad - tb[1]), caption, fill=(255, 255, 255), font=font)

    if gold_box is not None:
        draw_box(gold_box, GOLD_COLOR, "GOLD")
    if pred_box is not None:
        draw_box(pred_box, PRED_COLOR, "PRED")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG")
    return out_path
