import hashlib
import tempfile
import unittest
from pathlib import Path

from tools.build.build_web_playtest import verify_export


class WebExportStructureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.site = Path(self.tmp.name)
        self.payloads = {
            "index.html": b'<script src="index.js"></script>',
            "index.js": b"// engine loader",
            "index.wasm": b"\x00asm\x01\x00\x00\x00",
            "index.pck": b"GDPCmock"
        }
        for name, content in self.payloads.items():
            (self.site / name).write_bytes(content)

    def test_records_sizes_and_hashes(self):
        manifest = verify_export(self.site)
        self.assertEqual(set(manifest), set(self.payloads))
        for name, content in self.payloads.items():
            self.assertEqual(manifest[name]["bytes"], len(content))
            self.assertEqual(manifest[name]["sha256"], hashlib.sha256(content).hexdigest())

    def test_rejects_missing_or_empty_files(self):
        for name, content in self.payloads.items():
            with self.subTest(name=name):
                path = self.site / name
                path.unlink()
                with self.assertRaises(RuntimeError):
                    verify_export(self.site)
                path.write_bytes(b"")
                with self.assertRaises(RuntimeError):
                    verify_export(self.site)
                path.write_bytes(content)

    def test_rejects_invalid_binary_and_html(self):
        for name in ("index.wasm", "index.pck", "index.html"):
            with self.subTest(name=name):
                path = self.site / name
                path.write_bytes(b"not a valid export")
                with self.assertRaises(RuntimeError):
                    verify_export(self.site)
                path.write_bytes(self.payloads[name])


if __name__ == "__main__":
    unittest.main()
