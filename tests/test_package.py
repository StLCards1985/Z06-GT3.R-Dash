import io
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class RepositoryTests(unittest.TestCase):
    def test_readme_local_links_exist(self):
        for document in (ROOT / "README.md", ROOT / "docs" / "USER_GUIDE.md",
                         ROOT / "THIRD_PARTY_NOTICES.md"):
            text = document.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(((?:[^()]|\([^()]*\))+)\)", text):
                if "://" not in target and not target.startswith("#"):
                    target = target.split("#", 1)[0]
                    self.assertTrue((document.parent / unquote(target)).exists(), target)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for src in re.findall(r'<img\s+src="([^"]+)"', readme):
            self.assertTrue((ROOT / unquote(src)).is_file(), src)

    def test_release_documentation_matches_version_1(self):
        for name in ("README.md", "docs/USER_GUIDE.md", "docs/README.txt",
                     "docs/FEATURES.TXT", "docs/CHANGELOG.TXT", "THIRD_PARTY_NOTICES.md"):
            with self.subTest(document=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertRegex(text, r"(?i)version[: ]+\**1\.0")
        changelog = (ROOT / "docs" / "CHANGELOG.TXT").read_text(encoding="utf-8")
        self.assertIn("retrospective", changelog)

    def test_package_preserves_fonts_previews_and_map_bindings(self):
        with zipfile.ZipFile(ROOT / "dist" / "Corvette Z06 GT3R Dash.simhubdash") as archive:
            prefix = "Corvette Z06 GT3R Dash/"
            base = prefix + "Corvette Z06 GT3R Dash.djson"
            dashboard = json.loads(archive.read(base))
            metadata = json.loads(archive.read(base + ".metadata"))
            self.assertEqual(dashboard["Metadata"]["Title"], "Corvette Z06 GT3.R")
            self.assertEqual(metadata["Title"], "Corvette Z06 GT3.R")
            self.assertTrue(metadata["Description"].startswith("Version 1.0. "))
            self.assertEqual(dashboard["Metadata"]["Description"], metadata["Description"])
            for font in (ROOT / "assets" / "fonts").iterdir():
                self.assertEqual(archive.read(prefix + "_SHFonts/" + font.name), font.read_bytes())
            maps = []

            def walk(items):
                for item in items:
                    yield item
                    yield from walk(item.get("Childrens", []))

            for screen in dashboard["Screens"]:
                for item in walk(screen["Items"]):
                    if item["Name"] == "Map value":
                        maps.append(item["Bindings"]["Text"]["Formula"]["Expression"])
            self.assertEqual(len(maps), 3)
            for formula in maps:
                self.assertIn("[UDPConnectorDataPlugin.FuelMap] + 1", formula)
                self.assertIn("[UDPConnectorDataPlugin.FuelExt_fuelMap] + 1", formula)
            with zipfile.ZipFile(io.BytesIO(archive.read(base + ".ressources"))) as resources:
                self.assertEqual(len(resources.namelist()), len(dashboard["Images"]))
            self.assertEqual(len(list((ROOT / "docs" / "previews").glob("*.png"))), 11)


if __name__ == "__main__":
    unittest.main()
