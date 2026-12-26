import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from whatsapp_bot import build_message, load_contacts


class BotTest(unittest.TestCase):
    def test_only_opted_in_contacts_are_kept(self):
        contacts = load_contacts(ROOT / "sample_contacts.csv")
        self.assertEqual(list(contacts["FirstName"]), ["Alex", "sam"])

    def test_message_capitalises_name(self):
        self.assertEqual(build_message(" sam", "hello"), "Hi Sam, hello")

    def test_missing_column_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("FirstName,TelHP\nA,1\n")
            with self.assertRaisesRegex(ValueError, "OptIn"):
                load_contacts(path)


if __name__ == "__main__":
    unittest.main()
