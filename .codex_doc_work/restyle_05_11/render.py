import drawing as g
from custom import render_custom
import json

specs=json.loads((g.WORK/'specs.json').read_text(encoding='utf-8'))
for spec in specs:
    getattr(g,spec['type'])(spec)
render_custom()
g.finish()
