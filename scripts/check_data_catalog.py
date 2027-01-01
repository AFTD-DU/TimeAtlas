import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs' / 'data-catalog.json'
ALLOWED = {'integrated', 'verified_not_integrated', 'candidate'}
REQUIRED = {'id', 'topic', 'name', 'status', 'coverage', 'resolution', 'value', 'license', 'url', 'caveat'}

def main():
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    assert data.get('schema_version') == 1, 'unsupported catalog schema'
    rows = data.get('datasets')
    assert isinstance(rows, list) and rows, 'datasets must be a non-empty list'
    ids = [row.get('id') for row in rows]
    assert len(ids) == len(set(ids)), 'duplicate dataset id'
    for row in rows:
        missing = REQUIRED - set(row)
        assert not missing, f"{row.get('id')}: missing {sorted(missing)}"
        assert row['status'] in ALLOWED, f"{row['id']}: invalid status"
        assert row['url'].startswith('https://'), f"{row['id']}: URL must use HTTPS"
        assert all(isinstance(row[k], str) and row[k].strip() for k in REQUIRED), f"{row['id']}: blank metadata"
    print(f'Validated {len(rows)} TimeAtlas datasets; statuses: ' + ', '.join(f'{s}={sum(r["status"] == s for r in rows)}' for s in sorted(ALLOWED)))

if __name__ == '__main__':
    main()
