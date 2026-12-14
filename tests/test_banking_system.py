"""Unit tests for the educational banking application."""  # Describe this test module.
import tempfile  # Create isolated temporary folders for tests.
import unittest  # Provide Python's built-in testing framework.
from decimal import Decimal  # Compare money values exactly.
from pathlib import Path  # Build temporary file paths.
from unittest.mock import patch  # Replace the app's data-file path during tests.
import banking_system_cli as bank  # Import the application code being tested.


class BankingSystemTests(unittest.TestCase):  # Group related banking tests.
    def setUp(self):  # Prepare a clean data file before each test.
        self.temp_dir = tempfile.TemporaryDirectory()  # Create a temporary folder.
        self.bank_file = Path(self.temp_dir.name) / "bank.json"  # Set the test JSON file path.
        self.file_patch = patch.object(bank, "BANK_FILE", self.bank_file)  # Redirect the app to the test file.
        self.file_patch.start()  # Activate the patched path.

    def tearDown(self):  # Release resources after each test.
        self.file_patch.stop()  # Restore the original data-file path.
        self.temp_dir.cleanup()  # Remove the temporary folder.

    def test_pin_hashing_and_verification(self):  # Check salted PIN hashing and verification.
        saved_hash = bank.hash_pin("1234")  # Hash a valid PIN.
        self.assertNotEqual(saved_hash, "1234")  # Ensure the saved value is not plain text.
        self.assertTrue(saved_hash.startswith("pbkdf2_sha256$"))  # Check the hash format.
        self.assertEqual(bank.verify_pin("1234", saved_hash), (True, None))  # Accept the correct PIN.
        self.assertEqual(bank.verify_pin("9999", saved_hash), (False, None))  # Reject an incorrect PIN.

    def test_legacy_pin_is_upgraded(self):  # Check migration from the old plain-text format.
        verified, upgraded = bank.verify_pin("1234", "1234")  # Verify a legacy PIN.
        self.assertTrue(verified)  # Confirm the correct legacy PIN is accepted.
        self.assertTrue(upgraded.startswith("pbkdf2_sha256$"))  # Confirm a salted hash is returned.

    def test_invalid_pin_is_rejected(self):  # Check the four-digit PIN rule.
        with self.assertRaises(ValueError):  # Expect invalid PINs to raise a clear error.
            bank.hash_pin("12ab")  # Try to hash a PIN containing letters.

    def test_deposit_and_withdraw_use_exact_decimal(self):  # Check exact money calculations.
        account = bank.BankAccount("Test User", "123456", bank.hash_pin("1234"))  # Create a test account.
        self.assertTrue(account.deposit("10.25"))  # Deposit 10.25.
        self.assertTrue(account.withdraw("0.20"))  # Withdraw 0.20.
        self.assertEqual(account.balance, Decimal("10.05"))  # Check the exact remaining balance.

    def test_withdrawal_cannot_overdraw(self):  # Ensure withdrawals cannot exceed the balance.
        account = bank.BankAccount("Test User", "123456", bank.hash_pin("1234"), "5.00")  # Create an account with 5.00.
        self.assertFalse(account.withdraw("5.01"))  # Reject a withdrawal larger than the balance.
        self.assertEqual(account.balance, Decimal("5.00"))  # Confirm the balance did not change.

    def test_excess_decimal_places_are_rejected(self):  # Keep amounts within cent precision.
        with self.assertRaises(ValueError):  # Expect a validation error.
            bank.money_value("1.234")  # Try to use more than two decimal places.

    def test_json_data_can_be_saved_and_loaded(self):  # Check JSON persistence.
        records = [{"name": "Test User", "account": "123456", "pin_hash": bank.hash_pin("1234"), "balance": "3.50", "transactions": []}]  # Prepare a sample record.
        bank.save_accounts(records)  # Save the record to the temporary file.
        self.assertEqual(bank.load_accounts(), records)  # Confirm the record can be read back.

    def test_corrupt_json_is_not_treated_as_empty(self):  # Protect against accidental data loss.
        self.bank_file.write_text("{broken", encoding="utf-8")  # Write malformed JSON to the test file.
        with self.assertRaises(RuntimeError):  # Expect a clear loading error.
            bank.load_accounts()  # Try to load the malformed data.


if __name__ == "__main__":  # Run tests when this file is executed directly.
    unittest.main()  # Discover and run the test methods.
