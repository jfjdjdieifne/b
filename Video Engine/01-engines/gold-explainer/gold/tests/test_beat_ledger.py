import json
import tempfile
import unittest
from pathlib import Path
from engine.gold.validate_beat_ledger import main

EXAMPLE = Path(__file__).resolve().parents[1] / 'example_beat_ledger.json'

class BeatLedgerTests(unittest.TestCase):
    def test_example_ledger_passes_cross_field_checks(self):
        self.assertEqual(main(EXAMPLE), [])

    def test_text_match_transition_requires_matching_previous_word(self):
        data = json.loads(EXAMPLE.read_text())
        data['beats'][1]['transition_in']['match_word'] = 'HARBOR'
        with tempfile.NamedTemporaryFile('w', suffix='.json', encoding='utf-8', delete=False) as f:
            json.dump(data, f)
            path = Path(f.name)
        try:
            errors = main(path)
            self.assertTrue(any('does not pair' in e for e in errors), errors)
        finally:
            path.unlink(missing_ok=True)

    def test_moving_camera_requires_two_keyframes(self):
        data = json.loads(EXAMPLE.read_text())
        data['beats'][0]['camera']['keyframes'].pop()
        with tempfile.NamedTemporaryFile('w', suffix='.json', encoding='utf-8', delete=False) as f:
            json.dump(data, f)
            path = Path(f.name)
        try:
            errors = main(path)
            self.assertTrue(any('moving camera needs 2+ keyframes' in e for e in errors), errors)
        finally:
            path.unlink(missing_ok=True)

if __name__ == '__main__':
    unittest.main()
