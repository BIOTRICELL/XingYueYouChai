from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

from docx import Document


source = Path(r"E:\写教材\项目七_游戏角色控制与智能行为设计.docx")
final = Path(r"E:\unitywork\XingYueYouChai\教材输出\项目七_游戏角色控制与智能行为设计_工程配置版.docx")
doc = Document(final)

body_text = "\n".join(p.text for p in doc.paragraphs)
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            body_text += "\n" + cell.text

required = [
    "Automaton Bird",
    "SpikeTrap",
    "VentTrap",
    "BlowMachine",
    "GuideInteraction",
    "CitizenWanderController",
    "Mailbox",
    "PlayerInteractor",
    "【课后思考】",
]
missing = [term for term in required if term not in body_text]
forbidden = ["InteractionDemo", "NavMeshAgent", "TODO", "turn0", "<oai-"]
found_forbidden = [term for term in forbidden if term in body_text]

with zipfile.ZipFile(final) as archive:
    parts = set(archive.namelist())

result = {
    "final_path": str(final),
    "final_size": final.stat().st_size,
    "final_sha256": hashlib.sha256(final.read_bytes()).hexdigest(),
    "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "paragraphs": len(doc.paragraphs),
    "tables": len(doc.tables),
    "sections": len(doc.sections),
    "missing_required_terms": missing,
    "forbidden_terms_found": found_forbidden,
    "replacement_character_found": "\ufffd" in body_text,
    "package_part_count": len(parts),
    "preserved_parts_present": all(
        part in parts
        for part in [
            "word/styles.xml",
            "word/numbering.xml",
            "word/settings.xml",
            "word/header1.xml",
            "word/footer1.xml",
            "word/theme/theme1.xml",
        ]
    ),
}
print(json.dumps(result, ensure_ascii=False, indent=2))

if missing or found_forbidden or result["replacement_character_found"]:
    raise SystemExit(1)
if result["source_sha256"] != "927cf9ff50f42520ce0d5d885595cf065308e77dd94a42042e86130f41185076":
    raise SystemExit(2)
if len(doc.sections) != 1 or not result["preserved_parts_present"]:
    raise SystemExit(3)
