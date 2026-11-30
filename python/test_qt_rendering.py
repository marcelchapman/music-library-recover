import os
import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape


@unittest.skipUnless(sys.platform == "linux" and find_spec("PySide6"), "Linux Qt is required")
class QtRenderingTests(unittest.TestCase):
    def test_cjk_font_fallback_handles_missing_charset(self):
        latin = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        cjk = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
        if not latin.is_file() or not cjk.is_file():
            self.skipTest("The font fallback fixture needs DejaVu Sans and Noto Sans CJK")

        with TemporaryDirectory() as directory:
            config = Path(directory) / "fonts.conf"
            # Omit charset metadata from matched patterns without using the user's cache.
            config.write_text(f"""<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <dir>{latin.parent}</dir>
  <dir>{cjk.parent}</dir>
  <cachedir>{escape(directory)}</cachedir>
  <match target="font"><edit name="charset" mode="delete_all"/></match>
</fontconfig>
""", encoding="utf-8")
            probe = """
import resource

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontMetrics, QTextLayout
from PySide6.QtWidgets import QApplication

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
app = QApplication([])
font = QFont("DejaVu Sans")
metrics = QFontMetrics(font)
for name in ("中文专辑", "日本の音楽", "한국 음악"):
    assert metrics.elidedText(name, Qt.TextElideMode.ElideRight, 600) == name
    layout = QTextLayout(name, font)
    layout.beginLayout()
    line = layout.createLine()
    line.setLineWidth(600)
    layout.endLayout()
    glyphs = [glyph for run in layout.glyphRuns() for glyph in run.glyphIndexes()]
    assert glyphs and all(glyphs), (name, glyphs)
"""
            env = {**os.environ, "FONTCONFIG_FILE": str(config), "XDG_CACHE_HOME": directory,
                   "QT_QPA_PLATFORM": "offscreen"}
            result = subprocess.run(
                [sys.executable, "-B", "-X", "faulthandler", "-c", probe],
                env=env, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
