"""Opt-in screenshot annotator drawing numbered red (#D40000) callout boxes.

Only invoke this script when the user explicitly requests annotated screenshots
(e.g., malware analysis or reverse-engineering evidence walkthroughs).

Usage:
    python scripts/annotate_images.py --config annotations.json --raw-dir ./raw_imgs --out-dir ./annotated_imgs
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

from PIL import Image, ImageDraw, ImageFont

RED = (212, 0, 0)  # #D40000
WHITE = (255, 255, 255)

FONT_CANDIDATES = (
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\calibrib.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
)


def _get_font(px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, px)
    return ImageFont.load_default()


def _normalize_box(box: Mapping[str, Any] | Sequence[Any]) -> tuple[int, int, int, int, int, str, int, int | None]:
    if isinstance(box, Mapping):
        x0 = int(box["x0"])
        y0 = int(box["y0"])
        x1 = int(box["x1"])
        y1 = int(box["y1"])
        num = int(box["num"])
        badge_side = str(box.get("badge_side", "right"))
        stroke = int(box.get("stroke", 3))
        badge_sz = int(box["badge_sz"]) if box.get("badge_sz") is not None else None
        return x0, y0, x1, y1, num, badge_side, stroke, badge_sz

    if len(box) < 5:
        raise ValueError(f"Box list must contain at least 5 elements [x0, y0, x1, y1, num], got: {box!r}")
    x0, y0, x1, y1, num = int(box[0]), int(box[1]), int(box[2]), int(box[3]), int(box[4])
    badge_side = str(box[5]) if len(box) > 5 else "right"
    stroke = int(box[6]) if len(box) > 6 else 3
    badge_sz = int(box[7]) if len(box) > 7 and box[7] is not None else None
    return x0, y0, x1, y1, num, badge_side, stroke, badge_sz


def _draw_box(
    draw: ImageDraw.ImageDraw,
    img_w: int,
    img_h: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    num: int,
    stroke: int = 3,
    badge_side: str = "right",
    badge_sz: int | None = None,
) -> None:
    x0 = max(1, min(x0, img_w - 4))
    y0 = max(1, min(y0, img_h - 4))
    x1 = max(x0 + 6, min(x1, img_w - 2))
    y1 = max(y0 + 6, min(y1, img_h - 2))

    for t in range(stroke):
        draw.rectangle([x0 - t, y0 - t, x1 + t, y1 + t], outline=RED)

    if badge_sz is None:
        badge_sz = max(22, min(40, int(round(max(img_w, img_h) * 0.017))))
        if img_w >= 2400:
            badge_sz = max(badge_sz, 32)
        elif img_w <= 1000:
            badge_sz = max(20, min(26, badge_sz))

    gap = stroke + 2
    if badge_side == "right":
        bx0 = x1 + gap
        by0 = y0 - stroke
        if bx0 + badge_sz > img_w - 2:
            bx0 = x0 - gap - badge_sz
        if bx0 < 2:
            bx0 = x1 - badge_sz - 2
    elif badge_side == "left":
        bx0 = x0 - gap - badge_sz
        by0 = y0 - stroke
        if bx0 < 2:
            bx0 = x1 + gap
    elif badge_side == "top":
        bx0 = x0
        by0 = y0 - gap - badge_sz
        if by0 < 2:
            by0 = y1 + gap
    else:  # bottom
        bx0 = x0
        by0 = y1 + gap
        if by0 + badge_sz > img_h - 2:
            by0 = y0 - gap - badge_sz

    bx0 = max(2, min(bx0, img_w - badge_sz - 2))
    by0 = max(2, min(by0, img_h - badge_sz - 2))
    bx1 = bx0 + badge_sz
    by1 = by0 + badge_sz

    draw.rectangle([bx0, by0, bx1, by1], fill=RED)

    label = str(num)
    font = _get_font(int(round(badge_sz * 0.68)))
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = bx0 + (badge_sz - tw) / 2 - bbox[0]
    ty = by0 + (badge_sz - th) / 2 - bbox[1]
    draw.text((tx, ty), label, fill=WHITE, font=font)


def annotate_image(
    src_path: Path,
    dst_path: Path,
    boxes: Sequence[Mapping[str, Any] | Sequence[Any]],
) -> Path:
    """Draw numbered red callout boxes on src_path and save full-res PNG to dst_path."""
    if not src_path.exists():
        raise FileNotFoundError(f"Source image not found: {src_path}")

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    if not boxes:
        shutil.copy2(src_path, dst_path)
        return dst_path

    with Image.open(src_path) as img:
        canvas = img.convert("RGB")
        draw = ImageDraw.Draw(canvas)
        w, h = canvas.size
        for raw_box in boxes:
            x0, y0, x1, y1, num, badge_side, stroke, badge_sz = _normalize_box(raw_box)
            _draw_box(draw, w, h, x0, y0, x1, y1, num, stroke=stroke, badge_side=badge_side, badge_sz=badge_sz)
        canvas.save(str(dst_path), format="PNG")
    return dst_path


def annotate_batch(
    raw_dir: Path,
    out_dir: Path,
    annotations_map: Mapping[str, Sequence[Mapping[str, Any] | Sequence[Any]]],
) -> list[Path]:
    """Process a mapping of filename -> callout boxes from raw_dir into out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for filename, boxes in annotations_map.items():
        src = raw_dir / filename
        dst = out_dir / filename
        outputs.append(annotate_image(src, dst, boxes))
    return outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Vẽ khung đỏ (#D40000) đánh số chú thích lên ảnh chụp màn hình (module tùy chọn)."
    )
    parser.add_argument("--config", required=True, type=Path, help="File JSON ánh xạ tên ảnh -> danh sách khung.")
    parser.add_argument("--raw-dir", required=True, type=Path, help="Thư mục chứa ảnh gốc.")
    parser.add_argument("--out-dir", required=True, type=Path, help="Thư mục xuất ảnh đã chú thích.")
    args = parser.parse_args(argv)

    if not args.config.exists():
        print(f"ERROR: Không tìm thấy file cấu hình: {args.config}", file=sys.stderr)
        return 2
    if not args.raw_dir.exists():
        print(f"ERROR: Không tìm thấy thư mục ảnh gốc: {args.raw_dir}", file=sys.stderr)
        return 2

    annotations_map = json.loads(args.config.read_text(encoding="utf-8"))
    outputs = annotate_batch(args.raw_dir, args.out_dir, annotations_map)
    print(f"OK: Đã xử lý {len(outputs)} ảnh tại {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
