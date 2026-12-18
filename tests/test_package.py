"""Check the installed directory without relying on the checkout name."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/zzy-paper-review-jcr-1"


class PackageTest(unittest.TestCase):
    def test_skill_links(self):
        for folder in [ROOT, ROOT / "docs", SKILL, SKILL / "references", ROOT / "benchmarks"]:
            for md in folder.glob("*.md"):
                text = md.read_text(encoding="utf-8")
                for link in re.findall(r"\]\(([^) ]+)\)", text):
                    name = link.split("#")[0]
                    if name and "://" not in name:
                        self.assertTrue((md.parent / name).exists(), f"{md.name} -> {name}")

    def test_entry(self):
        main = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(main.startswith("---\nname: zzy-paper-review-jcr-1\ndescription: "))
        self.assertIn("$zzy-paper-review-jcr-1", (SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))
        for tool in ["audit", "recompute", "locate", "verify"]:
            path = SKILL / "scripts" / (tool + ".py")
            compile(path.read_text(encoding="utf-8"), path.name, "exec")


if __name__ == "__main__":
    unittest.main()
