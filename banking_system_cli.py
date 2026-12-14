"""Educational command-line banking application."""  # Describe this module.
import hashlib  # Provide PBKDF2 hashing for account PINs.
import hmac  # Compare credential values safely.
import json  # Read and write local account records.
import os  # Read configuration and replace files atomically.
import secrets  # Generate random salts and account numbers.
import tempfile  # Create temporary files for safe JSON updates.
from decimal import Decimal, InvalidOperation  # Represent money exactly.
from pathlib import Path  # Handle file paths portably.

BANK_FILE = Path(os.environ.get("BANK_FILE", "bank.json"))  # Allow a custom data-file path.
HASH_NAME = "pbkdf2_sha256"  # Identify the PIN-hashing algorithm.
HASH_ROUNDS = 310_000  # Set the PBKDF2 work factor.
CENT = Decimal("0.01")  # Define the smallest supported money unit.
ZERO = Decimal("0.00")  # Define a Decimal zero for comparisons.


def valid_pin(pin):  # Check the project's four-digit PIN rule.
    return isinstance(pin, str) and len(pin) == 4 and pin.isdigit()  # Accept exactly four digits.


def hash_pin(pin):  # Create a salted PBKDF2 hash for a PIN.
    if not valid_pin(pin):  # Reject a PIN that does not meet the format rule.
        raise ValueError("PIN must contain exactly four digits.")  # Explain the required format.
    salt = secrets.token_hex(16)  # Generate a random 16-byte salt.
    digest = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), bytes.fromhex(salt), HASH_ROUNDS)  # Derive a slow SHA-256-based hash.
    return f"{HASH_NAME}\u0024{HASH_ROUNDS}\u0024{salt}\u0024{digest.hex()}"  # Store algorithm, rounds, salt, and hash.


def verify_pin(pin, saved_value):  # Verify a PIN and support upgrading legacy records.
    if not isinstance(pin, str) or not isinstance(saved_value, str):  # Reject unexpected input types.
        return False, None  # Report an unsuccessful login.
    if not saved_value.startswith(HASH_NAME + "$"):  # Detect records from the old plain-text version.
        if hmac.compare_digest(pin, saved_value):  # Safely compare the legacy PIN.
            return True, hash_pin(pin)  # Return a replacement salted hash after successful verification.
        return False, None  # Reject an incorrect legacy PIN.
    try:  # Parse the stored hash fields.
        algorithm, rounds_text, salt, expected = saved_value.split("$", 3)  # Separate the hash components.
        rounds = int(rounds_text)  # Convert the saved iteration count to an integer.
        if algorithm != HASH_NAME or not 100_000 <= rounds <= 2_000_000:  # Reject unsupported or unreasonable hash settings.
            return False, None  # Treat malformed credentials as invalid.
        actual = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), bytes.fromhex(salt), rounds).hex()  # Recalculate the hash with the saved salt.
        return hmac.compare_digest(actual, expected), None  # Return whether the hashes match.
    except (ValueError, TypeError):  # Handle malformed stored hash data.
        return False, None  # Treat malformed credentials as invalid.


def money_value(value):  # Convert an amount to a precise two-decimal Decimal.
    try:  # Catch text that cannot be converted to a Decimal.
        amount = Decimal(str(value))  # Convert through text to avoid binary float artifacts.
    except (InvalidOperation, ValueError, TypeError):  # Handle invalid amount input.
        raise ValueError("Enter a valid amount.") from None  # Return a clear validation message.
    if not amount.is_finite():  # Reject NaN and infinity.
        raise ValueError("Amount must be a finite number.")  # Explain the validation rule.
    if amount != amount.quantize(CENT):  # Reject fractions smaller than one cent.
        raise ValueError("Amount can have no more than two decimal places.")  # Explain the precision rule.
    return amount.quantize(CENT)  # Return a value with exactly two decimal places.


def load_accounts():  # Load saved accounts without silently discarding corrupt data.
    if not BANK_FILE.exists():  # Check whether the data file exists.
        return []  # Start with an empty account list for a new installation.
    try:  # Read the existing JSON data.
        with BANK_FILE.open("r", encoding="utf-8") as file:  # Open the file with a consistent encoding.
            data = json.load(file)  # Parse the JSON text into Python objects.
    except (json.JSONDecodeError, OSError) as error:  # Catch invalid JSON and file access errors.
        raise RuntimeError(f"Could not read {BANK_FILE}: {error}") from error  # Stop rather than risk overwriting recoverable data.
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):  # Validate the expected account-list structure.
        raise RuntimeError("Account data must be a list of JSON objects.")  # Refuse malformed account data.
    return data  # Return the validated records.


def save_accounts(data):  # Save records through a temporary file and atomic replacement.
    temporary_name = None  # Remember the temporary file path for cleanup.
    try:  # Protect the save operation.
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=BANK_FILE.parent, delete=False) as file:  # Create a temporary file beside the destination.
            temporary_name = file.name  # Store the generated temporary path.
            json.dump(data, file, indent=4)  # Write readable JSON data.
            file.write("\n")  # End the JSON file with a newline.
        os.replace(temporary_name, BANK_FILE)  # Replace the old file only after writing succeeds.
    except OSError:  # Handle file-system failures.
        if temporary_name and os.path.exists(temporary_name):  # Check whether a temporary file remains.
            os.remove(temporary_name)  # Remove an incomplete temporary file.
        raise  # Pass the saving error back to the caller.


def generate_account_number(records):  # Generate a unique six-digit account number.
    used = {str(item.get("account", "")) for item in records}  # Collect account numbers already in use.
    while True:  # Continue until a unique number is generated.
        number = str(secrets.randbelow(900_000) + 100_000)  # Generate a random six-digit number.
        if number not in used:  # Check whether the number is unused.
            return number  # Return the unique number.


class BankAccount:  # Represent one customer's account and transactions.
    def __init__(self, name, account, pin_hash, balance="0.00", transactions=None):  # Initialize an account from saved or new details.
        self.name = name  # Store the account holder's name.
        self.account = str(account)  # Store the account number as text.
        self.pin_hash = pin_hash  # Store the PIN hash rather than the plain PIN.
        self.balance = money_value(balance)  # Store the balance as an exact Decimal.
        self.transactions = list(transactions or [])  # Copy transaction history into a new list.

    def deposit(self, amount):  # Add a valid positive amount to the balance.
        value = money_value(amount)  # Convert and validate the requested amount.
        if value <= ZERO:  # Reject zero and negative deposits.
            return False  # Leave the balance unchanged.
        self.balance += value  # Add the amount to the balance.
        self.transactions.append(f"Deposited {value:.2f}")  # Record the successful deposit.
        return True  # Report success to the caller.

    def withdraw(self, amount):  # Withdraw money when the amount is valid and affordable.
        value = money_value(amount)  # Convert and validate the requested amount.
        if value <= ZERO or value > self.balance:  # Reject non-positive amounts and overdrafts.
            return False  # Leave the balance unchanged.
        self.balance -= value  # Subtract the amount from the balance.
        self.transactions.append(f"Withdrawn {value:.2f}")  # Record the successful withdrawal.
        return True  # Report success to the caller.

    def change_pin(self, new_pin):  # Replace the PIN with a newly salted hash.
        if not valid_pin(new_pin):  # Check the new PIN format.
            return False  # Keep the existing hash if the PIN is invalid.
        self.pin_hash = hash_pin(new_pin)  # Hash the new PIN before storing it.
        return True  # Report that the PIN was changed.

    def to_dict(self):  # Convert this account into JSON-compatible data.
        return {  # Start the account record.
            "name": self.name,  # Save the account holder's name.
            "account": self.account,  # Save the account number.
            "pin_hash": self.pin_hash,  # Save the salted PIN hash.
            "balance": format(self.balance, ".2f"),  # Save money as a decimal string.
            "transactions": self.transactions,  # Save the transaction history.
        }  # Finish the account record.


class BankingApp:  # Coordinate account creation, login, and banking actions.
    def __init__(self):  # Load account records when the application starts.
        print("Welcome to the Banking System")  # Display the welcome message.
        self.data = load_accounts()  # Read the saved account list.
        self.current_account = None  # Begin with no customer logged in.

    def find_account_index(self, account_number):  # Find an account by its account number.
        for index, record in enumerate(self.data):  # Examine each saved record and its position.
            if record.get("account") == account_number:  # Compare the saved account number.
                return index  # Return the matching list position.
        return None  # Report that the account does not exist.

    def save_current_account(self):  # Update the active account and save all records.
        if self.current_account is None:  # Check whether a customer is logged in.
            return  # Do not save when no account is active.
        index = self.find_account_index(self.current_account.account)  # Find the active account record.
        if index is None:  # Check whether the record is not yet in the list.
            self.data.append(self.current_account.to_dict())  # Add it as a new record.
        else:  # Handle an account that already exists.
            self.data[index] = self.current_account.to_dict()  # Replace the old record with updated details.
        save_accounts(self.data)  # Persist the complete account list.

    def create_account(self):  # Collect details and create a customer account.
        name = input("Enter your name: ").strip()  # Read the name and remove surrounding spaces.
        if not name:  # Reject an empty name.
            print("Name cannot be empty.")  # Explain the input problem.
            return  # Stop account creation.
        pin = input("Set a 4-digit PIN: ").strip()  # Ask the customer to choose a PIN.
        if not valid_pin(pin):  # Validate the PIN before creating an account.
            print("PIN must contain exactly 4 digits.")  # Explain the PIN requirement.
            return  # Stop account creation.
        number = generate_account_number(self.data)  # Generate a unique account number.
        account = BankAccount(name, number, hash_pin(pin))  # Create an account with a salted PIN hash.
        self.data.append(account.to_dict())  # Add the account record to the in-memory list.
        save_accounts(self.data)  # Save the new account to the JSON file.
        print(f"Account created successfully. Your account number is {number}.")  # Display the new account number.
        print("Keep your account number safe; you will need it to log in.")  # Remind the customer to keep the number.

    def login(self):  # Authenticate a customer using an account number and PIN.
        number = input("Enter your account number: ").strip()  # Read the account number.
        pin = input("Enter your PIN: ").strip()  # Read the PIN.
        index = self.find_account_index(number)  # Find the matching account record.
        if index is None:  # Check whether the account exists.
            print("Account not found.")  # Explain that no matching account was found.
            return  # Stop the login attempt.
        record = self.data[index]  # Retrieve the matching account record.
        credential = record.get("pin_hash", record.get("pin", ""))  # Read a hashed PIN or a legacy plain-text PIN.
        verified, replacement_hash = verify_pin(pin, credential)  # Verify the PIN and prepare a hash migration if needed.
        if not verified:  # Reject an incorrect PIN.
            print("Incorrect PIN.")  # Display a generic authentication message.
            return  # Stop the login attempt.
        if replacement_hash:  # Check whether an old plain-text credential was upgraded.
            record["pin_hash"] = replacement_hash  # Save the replacement salted hash.
            record.pop("pin", None)  # Remove the legacy plain-text PIN.
            save_accounts(self.data)  # Persist the credential upgrade immediately.
        saved_hash = record.get("pin_hash", replacement_hash or credential)  # Get the credential to place in the account object.
        self.current_account = BankAccount(record["name"], record["account"], saved_hash, record.get("balance", "0.00"), record.get("transactions", []))  # Build the authenticated account object.
        print(f"Welcome back, {self.current_account.name}!")  # Confirm successful login.

    def require_login(self):  # Protect actions that require an authenticated customer.
        if self.current_account is None:  # Check whether a customer is logged in.
            print("Please log in first.")  # Explain why the action cannot continue.
            return False  # Tell the caller to stop.
        return True  # Allow the action to continue.

    def transfer_to(self, recipient_number, amount):  # Transfer money between two local accounts.
        if not self.require_login():  # Ensure the sender is logged in.
            return False  # Stop when there is no authenticated sender.
        index = self.find_account_index(recipient_number)  # Find the recipient record.
        if index is None or recipient_number == self.current_account.account:  # Reject unknown or same-account transfers.
            return False  # Leave both accounts unchanged.
        value = money_value(amount)  # Validate the amount as a Decimal.
        if value <= ZERO or value > self.current_account.balance:  # Reject invalid amounts and insufficient funds.
            return False  # Leave both accounts unchanged.
        record = self.data[index]  # Retrieve the recipient's saved record.
        recipient_credential = record.get("pin_hash", record.get("pin", ""))  # Preserve new or legacy credential data.
        recipient = BankAccount(record["name"], record["account"], recipient_credential, record.get("balance", "0.00"), record.get("transactions", []))  # Build a recipient account object.
        self.current_account.balance -= value  # Deduct the amount from the sender.
        self.current_account.transactions.append(f"Transferred {value:.2f} to {recipient_number}")  # Record the outgoing transfer.
        recipient.balance += value  # Add the amount to the recipient.
        recipient.transactions.append(f"Received {value:.2f} from {self.current_account.account}")  # Record the incoming transfer.
        self.data[index] = recipient.to_dict()  # Replace the recipient's record with the updated values.
        self.save_current_account()  # Save the sender and recipient records together.
        return True  # Report a successful transfer.

    def show_menu(self):  # Display the available banking operations.
        print("\n" + "=" * 32)  # Print a visual separator.
        print("1. Create Account")  # Display the account creation option.
        print("2. Login")  # Display the login option.
        print("3. Deposit")  # Display the deposit option.
        print("4. Withdraw")  # Display the withdrawal option.
        print("5. Check Balance")  # Display the balance option.
        print("6. Show Transactions")  # Display the transaction history option.
        print("7. Transfer Money")  # Display the transfer option.
        print("8. Change PIN")  # Display the PIN change option.
        print("9. Exit")  # Display the exit option.
        print("=" * 32)  # Close the menu with a separator.

    def run(self):  # Keep the application running until the user exits.
        while True:  # Repeat the menu and action process.
            self.show_menu()  # Display the menu.
            choice = input("Enter your option (1-9): ").strip()  # Read the selected option.
            if choice == "1":  # Handle account creation.
                self.create_account()  # Start the account creation process.
            elif choice == "2":  # Handle login.
                self.login()  # Start the login process.
            elif choice in {"3", "4", "5", "6", "7", "8"}:  # Handle actions that require login.
                if not self.require_login():  # Check login status before the selected action.
                    continue  # Return to the menu when login is required.
                if choice in {"3", "4"}:  # Handle deposits and withdrawals.
                    prompt = "Enter deposit amount: " if choice == "3" else "Enter withdrawal amount: "  # Choose the matching prompt.
                    try:  # Catch invalid amount input.
                        amount = money_value(input(prompt).strip())  # Read and validate the amount.
                        succeeded = self.current_account.deposit(amount) if choice == "3" else self.current_account.withdraw(amount)  # Run the selected transaction.
                        if succeeded:  # Check whether the transaction succeeded.
                            self.save_current_account()  # Save the updated balance and history.
                            print("Transaction completed successfully.")  # Confirm the transaction.
                        else:  # Handle a rejected transaction.
                            print("Transaction rejected. Check the amount and available balance.")  # Explain the rejection.
                    except ValueError as error:  # Handle invalid text or precision.
                        print(error)  # Display the validation message.
                elif choice == "5":  # Handle balance inquiries.
                    print(f"Current balance: {self.current_account.balance:.2f}")  # Display the current balance.
                elif choice == "6":  # Handle transaction history requests.
                    if self.current_account.transactions:  # Check whether there are saved transactions.
                        for item in self.current_account.transactions:  # Visit each transaction.
                            print(item)  # Display the current transaction.
                    else:  # Handle an empty transaction history.
                        print("No transactions have been made yet.")  # Explain that there are no records.
                elif choice == "7":  # Handle money transfers.
                    target = input("Enter recipient account number: ").strip()  # Read the recipient's account number.
                    try:  # Validate the transfer amount.
                        amount = money_value(input("Enter amount to transfer: ").strip())  # Read and validate the amount.
                        if self.transfer_to(target, amount):  # Attempt the transfer.
                            print("Transfer completed successfully.")  # Confirm success.
                        else:  # Handle an unsuccessful transfer.
                            print("Transfer rejected. Check the recipient and available balance.")  # Explain the rejection.
                    except ValueError as error:  # Handle invalid amount input.
                        print(error)  # Display the validation message.
                elif choice == "8":  # Handle PIN changes.
                    new_pin = input("Enter your new 4-digit PIN: ").strip()  # Read the replacement PIN.
                    if self.current_account.change_pin(new_pin):  # Validate and hash the replacement PIN.
                        self.save_current_account()  # Save the new credential hash.
                        print("PIN changed successfully.")  # Confirm the PIN change.
                    else:  # Handle an invalid replacement PIN.
                        print("PIN must contain exactly 4 digits.")  # Explain the PIN requirement.
            elif choice == "9":  # Handle application exit.
                print("Thank you for using the Banking System.")  # Display a closing message.
                break  # Exit the application loop.
            else:  # Handle an invalid menu choice.
                print("Invalid choice. Please choose a number from 1 to 9.")  # Ask the user to choose again.


if __name__ == "__main__":  # Run the application only when this file is executed directly.
    BankingApp().run()  # Create the application and start its menu loop.
