from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path


source = Path(sys.argv[1])
output = Path(sys.argv[2])
items = []
with zipfile.ZipFile(source) as archive:
    for info in sorted(archive.infolist(), key=lambda item: item.filename):
        data = archive.read(info.filename)
        items.append({
            "path": info.filename,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
