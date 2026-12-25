"""Check VID-PX visual preflight evidence/bytes, not visual merit or medical facts."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import re
import struct
import sys

APPROVALS = {"user-approved", "user-selected-reference"}
BASE_ROLES = {"reference_match", "shape_and_crop", "visual_causality", "social_safe"}
PNG = b"\x89PNG\r\n\x1a\n"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def words(value, where, minimum=1):
    require(isinstance(value, str) and len(value.strip()) >= minimum, f"Thiếu mô tả: {where}")
    return value.strip()


def file_ref(ref, root, name, is_proof=False, phone=False):
    require(isinstance(ref, dict), f"Thiếu tệp: {name}")
    rel = Path(words(ref.get("path"), name))
    require(not rel.is_absolute() and ".." not in rel.parts, f"Đường dẫn ra ngoài project: {name}")
    p = (root / rel).resolve()
    require(p.is_relative_to(root) and p.is_file(), f"Không đọc được đúng tệp project: {name}")
    digest = ref.get("sha256")
    require(isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest),
            f"SHA-256 không hợp lệ: {name}")
    h = sha256()
    with p.open("rb") as f:
        head = f.read(24)
        h.update(head)
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    require(h.hexdigest() == digest, f"Sai byte/hash: {name}: {rel}")
    if is_proof:
        require(len(head) == 24 and head[:8] == PNG and head[12:16] == b"IHDR",
                f"Proof không phải PNG: {name}")
        if phone:
            require(struct.unpack(">II", head[16:24]) == (360, 640), "Proof phone phải 360×640")
    return p, digest


def validate(data, project_root):
    root = Path(project_root).resolve(strict=True)
    require(isinstance(data, dict) and root.is_dir(), "Thiếu JSON project hợp lệ")
    ref = data.get("reference", {})
    require(isinstance(ref, dict), "Thiếu bản tham chiếu")
    require(ref.get("approval") in APPROVALS, "Tham chiếu tạm/kỹ thuật không thay được mẫu đã chọn/duyệt")
    for k in ("title", "version", "locator"):
        words(ref.get(k), "reference." + k)
    file_ref(ref.get("file"), root, "reference.file")
    has_character = data.get("has_character")
    require(type(has_character) is bool, "Khai rõ has_character")
    entries = data.get("assets")
    require(isinstance(entries, list) and entries, "Thiếu tài sản thực dùng trong renderer")
    roles = set()
    bound = {}
    for i, a in enumerate(entries):
        require(isinstance(a, dict), f"Asset {i} không hợp lệ")
        key = words(a.get("role"), f"asset {i} role")
        words(a.get("version"), key + ".version")
        mode = a.get("mode")
        require(mode in {"exact", "adapted", "new"}, f"Không rõ hệ tài sản: {key}")
        p, digest = file_ref(a.get("actual"), root, key + ".actual")
        if mode in {"exact", "adapted"}:
            _, base = file_ref(a.get("base"), root, key + ".base")
            if mode == "exact":
                require(base == digest, f"Khai y nguyên nhưng byte khác: {key}")
            else:
                require(base != digest, f"Adapted nhưng byte không đổi: {key}")
        if mode != "exact":
            words(a.get("change"), key + ".change", 8)
        roles.add(key)
        bound.setdefault(key, []).append(p)
    if has_character:
        require("character" in roles, "Có người nhưng thiếu asset role character")
    pfs = data.get("proofs", {})
    require(isinstance(pfs, dict), "Thiếu proof renderer")
    checks = {"comparison", "wide", "close", "phone"} | ({"poses"} if has_character else set())
    paths = {k: file_ref(pfs.get(k), root, "proofs." + k, True, phone=k == "phone")[0] for k in checks}
    require(paths["comparison"] != paths["phone"], "Cần proof so cạnh riêng và proof 360 có UI riêng")
    if has_character:
        require(paths["poses"] != paths["comparison"] and paths["poses"] != paths["phone"],
                "Cần bảng pose trước/tại/sau riêng")
    review = data.get("review", {})
    require(isinstance(review, dict) and review.get("decision") == "pass",
            "Chưa qua duyệt hình tĩnh; không full render")
    words(review.get("reviewer"), "review.reviewer")
    crit = review.get("criteria", {})
    require(isinstance(crit, dict), "Thiếu các tiêu chí đã đọc")
    goals = BASE_ROLES | ({"limbs", "expression"} if has_character else set())
    for key in sorted(goals):
        item = crit.get(key, {})
        require(isinstance(item, dict) and item.get("status") == "pass", f"Còn mục chưa đạt: {key}")
        words(item.get("evidence"), "review.criteria." + key, 10)
    return bound


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("--root", type=Path, required=True)
    a = p.parse_args()
    assets = validate(json.loads(a.manifest.read_text(encoding="utf-8")), a.root)
    print("PREFLIGHT EVIDENCE PASS: %s tệp nguồn đã khớp; không thay kiểm hình/PIX." %
          sum(map(len, assets.values())))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError) as exc:
        print(f"PREFLIGHT BLOCK: {exc}", file=sys.stderr)
        sys.exit(2)
