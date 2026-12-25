import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

SCRIPT = Path(__file__).with_name("remove-vk-clips-menu-entry.py")
SPEC = importlib.util.spec_from_file_location("remove_vk_clips_menu_entry", SCRIPT)
PATCHER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(PATCHER)
EXPECTED = PATCHER.EXPECTED
remove_clips_item = PATCHER.remove_clips_item
verify_report = PATCHER.verify_report


class RemoveVkClipsMenuEntryTest(unittest.TestCase):
    def write_report(self, folder: Path, **overrides) -> Path:
        report = dict(EXPECTED)
        report.update(overrides)
        path = folder / "host-report.json"
        path.write_text(json.dumps(report), encoding="utf-8")
        return path

    def write_menu(self, folder: Path, xml: str) -> Path:
        path = folder / "vk_left_menu.xml"
        path.write_text(xml, encoding="utf-8")
        return path

    def test_removes_only_clips_and_preserves_other_menu_items(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = self.write_menu(folder, """<menu xmlns:android="http://schemas.android.com/apk/res/android">
                <item android:id="@+id/menu_newsfeed" />
                <item android:id="@+id/menu_clips" />
                <item android:id="@+id/menu_messages" />
                <item android:id="@+id/menu_audios" />
            </menu>""")
            output = folder / "out" / "vk_left_menu.xml"

            remove_clips_item(source, output)

            ids = [
                item.attrib["{http://schemas.android.com/apk/res/android}id"]
                for item in ET.parse(output).getroot()
            ]
            self.assertEqual(
                ["@+id/menu_newsfeed", "@+id/menu_messages", "@+id/menu_audios"],
                ids,
            )
            self.assertIn("menu_clips", source.read_text(encoding="utf-8"))

    def test_requires_exactly_one_clips_item(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = self.write_menu(folder, """<menu xmlns:android="http://schemas.android.com/apk/res/android">
                <item android:id="@+id/menu_newsfeed" />
            </menu>""")
            with self.assertRaisesRegex(ValueError, "found 0"):
                remove_clips_item(source, folder / "out.xml")

    def test_rejects_duplicate_clips_items(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = self.write_menu(folder, """<menu xmlns:android="http://schemas.android.com/apk/res/android">
                <item android:id="@+id/menu_clips" />
                <item android:id="@id/menu_clips" />
            </menu>""")
            with self.assertRaisesRegex(ValueError, "found 2"):
                remove_clips_item(source, folder / "out.xml")

    def test_rejects_unrecognized_host_report(self):
        with tempfile.TemporaryDirectory() as temp:
            report = self.write_report(Path(temp), sha256="0" * 64)
            with self.assertRaisesRegex(ValueError, "does not match"):
                verify_report(report)


if __name__ == "__main__":
    unittest.main()
