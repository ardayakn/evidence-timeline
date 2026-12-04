"""Reproduce collection, integrity validation and tamper detection with synthetic files."""
import json
from pathlib import Path
import tempfile
from collect import collect
from verify import verify


def main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'auth.log').write_text('2026-12-03T10:00:00Z synthetic failed login\n2026-12-03T10:01:00Z synthetic successful login\n')
        (root / 'export.csv').write_text('id,value\nexample,synthetic\n')
        collect([root / 'auth.log', root / 'export.csv'], root / 'evidence')
        before = verify(root / 'evidence')
        (root / 'evidence/0002.bin').write_text('changed after collection')
        after = verify(root / 'evidence', before['manifest_sha256'])
        assert before['passed'] and not after['passed']
        print(json.dumps({'before': before, 'after': after}, indent=2))


if __name__ == '__main__':
    main()
