"""Builds dist/model2vrm-<version>.zip, the file you install in Blender.   python build.py"""

import re
import zipfile
from pathlib import Path

here = Path(__file__).resolve().parent
src = here / "model2vrm"
version = re.search(r'^version = "(.+)"', (src / "blender_manifest.toml").read_text(encoding="utf-8"), re.M)[1]
out = here / "dist" / f"model2vrm-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name in ("__init__.py", "blender_manifest.toml"):
        z.write(src / name, name)
    z.write(here / "LICENSE", "LICENSE")
print(out)
