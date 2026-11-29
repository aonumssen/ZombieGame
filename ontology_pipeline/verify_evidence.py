"""Check the submitted files against the saved content manifest."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / 'evidence/manifest.json').read_text())
errors = []
for item in manifest['files']:
    path = root / item['path']
    if not path.is_file():
        errors.append('missing ' + item['path'])
    elif hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
        errors.append('changed ' + item['path'])
if errors:
    print('\n'.join(errors))
    raise SystemExit(1)
print('Verified', len(manifest['files']), 'submitted file hashes.')
