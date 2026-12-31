"""Tests for opt-in scripts/annotate_images.py."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.annotate_images import annotate_batch, annotate_image


def _make_blank_png(path: Path, size: tuple[int, int] = (1200, 800)) -> Path:
    img = Image.new("RGB", size, (255, 255, 255))
    img.save(str(path), format="PNG")
    return path


def test_annotate_image_preserves_dimensions_and_draws_red_box(tmp_path: Path):
    src = _make_blank_png(tmp_path / "raw.png", size=(1200, 800))
    dst = tmp_path / "out.png"

    boxes = [
        {"x0": 100, "y0": 100, "x1": 400, "y1": 200, "num": 1, "badge_side": "right"},
    ]
    annotate_image(src, dst, boxes)

    assert dst.exists()
    with Image.open(dst) as result:
        assert result.size == (1200, 800)
        # Border line at top edge (x=250, y=100) must be #D40000 red
        r, g, b = result.convert("RGB").getpixel((250, 100))
        assert (r, g, b) == (212, 0, 0)


def test_annotate_batch_handles_dict_and_list_formats_and_copy(tmp_path: Path):
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "out"
    raw_dir.mkdir()
    _make_blank_png(raw_dir / "img_01.png", size=(1000, 600))
    _make_blank_png(raw_dir / "img_02.png", size=(800, 500))

    config = {
        "img_01.png": [[50, 50, 250, 120, 1, "right"]],
        "img_02.png": [],
    }
    processed = annotate_batch(raw_dir, out_dir, config)
    assert len(processed) == 2
    assert (out_dir / "img_01.png").exists()
    assert (out_dir / "img_02.png").exists()

    with Image.open(out_dir / "img_01.png") as im1:
        assert im1.size == (1000, 600)
    with Image.open(out_dir / "img_02.png") as im2:
        assert im2.size == (800, 500)


def test_annotate_batch_raises_on_missing_source(tmp_path: Path):
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "out"
    raw_dir.mkdir()
    with pytest.raises(FileNotFoundError):
        annotate_batch(raw_dir, out_dir, {"missing.png": []})


def test_annotate_images_cli_exits_zero(tmp_path: Path):
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "out"
    raw_dir.mkdir()
    _make_blank_png(raw_dir / "ev1.png", size=(1400, 900))

    cfg_path = tmp_path / "annotations.json"
    cfg_path.write_text(
        json.dumps({"ev1.png": [{"x0": 80, "y0": 80, "x1": 360, "y1": 160, "num": 1}]}),
        encoding="utf-8",
    )

    res = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "annotate_images.py"),
            "--config",
            str(cfg_path),
            "--raw-dir",
            str(raw_dir),
            "--out-dir",
            str(out_dir),
        ],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    assert (out_dir / "ev1.png").exists()
