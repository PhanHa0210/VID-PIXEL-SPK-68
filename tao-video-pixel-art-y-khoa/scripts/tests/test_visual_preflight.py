import copy
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_visual_preflight import validate


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        def image(key, size=(360, 640)):
            p = self.root / (key + ".png")
            Image.new("RGBA", size, (255, 240, 243, 255)).save(p)
            return {"path": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        base = image("hero-source")
        new = image("hero-modified", (360, 641))
        self.d = {
            "reference": {"title": "V22", "version": "selected", "locator": "00:04.0",
                          "approval": "user-selected-reference", "file": image("ref")},
            "has_character": True,
            "assets": [{"role": "character", "version": "B", "actual": new, "base": base,
                        "mode": "adapted", "change": "New arm cel with masked base arm."}],
            "proofs": {k: image(k) for k in ("comparison", "wide", "close", "phone", "poses")},
            "review": {"reviewer": "fixture", "decision": "pass",
                       "criteria": {n: {"status": "pass", "evidence": "Fixture proof frame 42"}
                                    for n in ("reference_match", "shape_and_crop", "visual_causality",
                                              "social_safe", "limbs", "expression")}},
        }
    def test_happy_binding(self):
        self.assertEqual(validate(self.d, self.root)["character"][0], self.root / "hero-modified.png")
    def blocked(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            validate(self.d, self.root)
    def test_provisional_reference(self):
        self.d["reference"]["approval"] = "provisional"
        self.blocked("Tham chiếu tạm")
    def test_changed_bytes(self):
        (self.root / self.d["assets"][0]["actual"]["path"]).write_bytes(b"silently replaced")
        self.blocked("Sai byte")
    def test_false_exact_reuse(self):
        self.d["assets"][0]["mode"] = "exact"
        self.blocked("Khai y nguyên")
    def test_missing_pose_board(self):
        del self.d["proofs"]["poses"]
        self.blocked("proofs.poses")
    def test_open_limb_review(self):
        self.d["review"]["criteria"]["limbs"]["status"] = "pending"
        self.blocked("chưa đạt.*limbs")
    def test_phone_preview_has_real_dimensions(self):
        self.d["proofs"]["phone"] = self.d["assets"][0]["actual"]
        self.blocked("360×640")
    def test_escape_path(self):
        self.d["reference"]["file"]["path"] = "../outside.png"
        self.blocked("ra ngoài project")
    def test_no_character_requires_no_fabricated_pose_check(self):
        self.d["has_character"]=False
        self.d["assets"][0]["role"]="anatomy"
        del self.d["proofs"]["poses"]
        self.assertIn("anatomy", validate(self.d,self.root))
if __name__ == "__main__":
    unittest.main()
