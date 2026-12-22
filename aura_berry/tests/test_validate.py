import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate import validate

class AuraBerryValidationTests(unittest.TestCase):
    def test_registry_is_consistent(self):
        self.assertEqual(validate(), [])

if __name__ == "__main__":
    unittest.main()
