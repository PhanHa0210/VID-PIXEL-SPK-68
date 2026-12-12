"""Export the reusable layers and sprite sheets from the IUD reference."""

import argparse
import json
from math import ceil, tau
from pathlib import Path

from PIL import Image, ImageDraw

from tai_san_vong_tranh_thai import (
    SIZE, background, burst, iud_overlay, mucus_overlay, release_particles, sperm, uterus_base,
)


DEFAULT_OUT = Path(__file__).resolve().parents[1] / "assets/thu-vien/vong-tranh-thai"


def save_atlas(output, name, size, columns, count, anchor, paint, *, loop=False):
    width, height = size
    sheet = Image.new("RGBA", (width * columns, height * ceil(count / columns)))
    for frame in range(count):
        cell = Image.new("RGBA", size)
        paint(ImageDraw.Draw(cell), *anchor, frame)
        sheet.alpha_composite(cell, ((frame % columns) * width, (frame // columns) * height))
    sheet.save(output / name)
    return {"file": name, "frame_size": size, "columns": columns, "frames": count,
            "anchor": anchor, "loop": loop}


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    layers = {
        "background": "nen-xanh-ngoc.png",
        "anatomy": "tu-cung-mat-cat.png",
        "mucus": "lop-chat-nhay.png",
        "iud": "lop-vong-noi-tiet.png",
    }
    background().save(output / layers["background"])
    uterus_base().save(output / layers["anatomy"])
    mucus_overlay().save(output / layers["mucus"])
    iud_overlay().save(output / layers["iud"])

    animations = {}
    for name, bright in (("sperm_bright", True), ("sperm_muted", False)):
        file = "tinh-trung-sang.png" if bright else "tinh-trung-diu.png"
        animations[name] = save_atlas(
            output, file, (32, 40), 6, 12, (16, 8),
            lambda draw, x, y, frame: sperm(draw, x, y, tau * frame / 12, bright=bright),
            loop=True,
        )
    animations["pop"] = save_atlas(
        output, "pop.png", (52, 40), 4, 8, (26, 20),
        lambda draw, x, y, frame: burst(draw, x, y, max(0, 1-frame/7), "#fff0b1"),
    )
    animations["particle_release"] = save_atlas(
        output, "hat-bung-sang.png", (64, 44), 7, 21, (16, 24),
        lambda draw, x, y, frame: release_particles(draw, x, y, 1, frame),
    )
    manifest = {
        "source": "Vòng tránh thai hoạt động thế nào?",
        "reference": "../../mau-vong-tranh-thai.mp4",
        "native_canvas": SIZE,
        "reference_fps": 30,
        "layers": layers,
        "composition_order": ["background", "anatomy", "mucus", "iud"],
        "anchors": {"uterine_cavity": [180, 270], "cervix": [180, 385],
                    "iud_reservoir": [180, 253], "ovary_left": [53, 261], "ovary_right": [307, 261]},
        "animations": animations,
    }
    (output / "danh-muc.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n",
                                         encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=DEFAULT_OUT)
    export(cli.parse_args().out)
