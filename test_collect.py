from pathlib import Path
import tempfile
import unittest
from collect import collect


class EvidenceTests(unittest.TestCase):
    def test_collected_bytes_and_known_hash(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/'example'
            source.write_bytes(b'')
            result=collect([source],root/'evidence')
            self.assertEqual(result['artifacts'][0]['sha256'],'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')
            self.assertEqual((root/'evidence/0001.bin').read_bytes(),b'')

    def test_existing_evidence_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                collect([],Path(d))

    def test_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'source').write_text('example')
            (root/'link').symlink_to(root/'source')
            with self.assertRaises(OSError):
                collect([root/'link'],root/'evidence')

    def test_collection_can_be_verified_and_tampering_is_detected(self):
        from verify import verify
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / 'example.log'
            source.write_text('synthetic event')
            collect([source], root / 'evidence')
            first = verify(root / 'evidence')
            self.assertTrue(first['passed'])
            self.assertTrue(verify(root / 'evidence', first['manifest_sha256'])['manifest_authenticated'])
            (root / 'evidence/0001.bin').write_text('changed')
            self.assertEqual(verify(root / 'evidence')['findings'][0]['rule'], 'integrity_mismatch')

    def test_manifest_path_traversal_is_rejected(self):
        from verify import timeline
        with self.assertRaises(ValueError):
            timeline({'collected_utc': '2026-12-03T00:00:00+00:00', 'artifacts': [{'artifact': '../escape.bin'}]})
