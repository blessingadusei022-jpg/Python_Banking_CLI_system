# Import os to check whether the account data file exists.
import os
# Import json to save account information and read it back later.
import json
# Import random to create account numbers that are difficult to predict.
import random
# Import math to check that money amounts are finite numbers.
import math

# Store the name of the JSON file used to keep account information.
BANK_FILE = "bank.json"


def load_accounts():
    """Load all saved bank account records from the JSON file."""
    # Check whether the account file exists before trying to read it.
    if not os.path.exists(BANK_FILE):
        # Return an empty list when no accounts have been saved yet.
        return []

    try:
        # Open the account file in read mode ("r").
        with open(BANK_FILE, "r") as file:
            # Convert the JSON text in the file into a Python object.
            data = json.load(file)
            # Return the data only when it is a list of account records.
            return data if isinstance(data, list) else []
    # Handle invalid JSON or file access errors without crashing the application.
    except (json.JSONDecodeError, OSError):
        # Use an empty list when the file cannot be read.
        return []


def save_accounts(data):
    """Save the complete list of account records to the JSON file."""
    # Open the account file in write mode ("w"), replacing its previous contents.
    with open(BANK_FILE, "w") as file:
        # Convert the Python list into readable JSON text.
        json.dump(data, file, indent=4)


def generate_account_number(existing_data):
    """Create a six-digit account number that is not already being used."""
    # Build a set containing account numbers that already exist.
    # A set makes it easy to check whether a number has already been used.
    existing_numbers = {account["account"] for account in existing_data}
    # Keep generating numbers until a number that is not in the set is found.
    while True:
        # Generate a random number from 100000 to 999999 and convert it to text.
        number = str(random.randint(100000, 999999))
        # Check whether the generated number is new.
        if number not in existing_numbers:
            # Return the unused account number.
            return number


def valid_pin(pin):
    """Return True only when the PIN contains exactly four digits."""
    # isdigit() checks that every character is a digit; len() checks its length.
    return pin.isdigit() and len(pin) == 4


class BankAccount:
    """Represent one customer's account and the actions they can perform."""

    def __init__(self, name, account, pin, balance=0, transactions=None):
        # Save the customer's name inside this account object.
        self.name = name
        # Save the account number inside this account object.
        self.account = account
        # Save the account PIN (plain text in this educational version).
        self.pin = pin
        # Save the current amount of money in the account.
        self.balance = balance
        # Use the supplied transaction list, or create a new empty list.
        # The conditional prevents different accounts from sharing one list.
        self.transactions = transactions if transactions is not None else []

    def deposit(self, amount):
        """Add a valid amount of money to this account."""
        # Reject NaN, infinity, zero, and negative deposit amounts.
        if not math.isfinite(amount) or amount <= 0:
            # Tell the user why the deposit cannot be completed.
            print("\nInvalid deposit amount.")
            # Return False to show that the deposit did not happen.
            return False

        # Add the deposit amount to the account's current balance.
        self.balance += amount
        # Record the deposit in the account's transaction history.
        self.transactions.append(f"Deposited ${amount:.2f}")
        # Display the successful deposit amount with two decimal places.
        print(f"\nSuccessfully deposited ${amount:.2f}")
        # Return True to show that the deposit was successful.
        return True

    def withdraw(self, amount):
        """Remove money from the account when the amount is valid and affordable."""
        # Reject NaN, infinity, zero, and negative withdrawal amounts.
        if not math.isfinite(amount) or amount <= 0:
            # Explain that the entered withdrawal amount is invalid.
            print("\nInvalid withdrawal amount.")
            # Return False because no money should be removed.
            return False
        # Check whether the customer has enough money for this withdrawal.
        if amount > self.balance:
            # Inform the user that the account does not have enough money.
            print("\nInsufficient balance.")
            # Return False because the withdrawal cannot be completed.
            return False

        # Subtract the withdrawal amount from the current balance.
        self.balance -= amount
        # Add a record of the withdrawal to the transaction history.
        self.transactions.append(f"Withdrawn ${amount:.2f}")
        # Display the amount that was successfully withdrawn.
        print(f"\nSuccessfully withdrawn ${amount:.2f}")
        # Return True to show that the withdrawal was successful.
        return True

    def check_balance(self):
        """Display the current account balance."""
        # :.2f formats the balance to show exactly two decimal places.
        print(f"\nCurrent balance: ${self.balance:.2f}")

    def show_transactions(self):
        """Display every transaction saved for this account."""
        # Print a heading before displaying the transaction records.
        print("\nTransaction History:")
        # Check whether the transaction list is empty.
        if not self.transactions:
            # Tell the user when there are no transactions to display.
            print("No transactions have been made yet.")
        else:
            # Loop through each transaction in the list.
            for transaction in self.transactions:
                # Display the current transaction.
                print(transaction)

    def change_pin(self, new_pin):
        """Change the account PIN after checking the new PIN format."""
        # Use valid_pin() to make sure the new PIN contains four digits.
        if not valid_pin(new_pin):
            # Explain the PIN rule when the new PIN is not valid.
            print("PIN must contain exactly 4 digits.")
            # Return False because the PIN has not been changed.
            return False

        # Replace the old PIN with the new valid PIN.
        self.pin = new_pin
        # Confirm that the PIN has been changed.
        print("\nPIN changed successfully.")
        # Return True so the app knows it can save the updated account.
        return True

    def to_dict(self):
        """Convert this account object into a dictionary for JSON storage."""
        # JSON stores simple data types, so return the object's details as a dictionary.
        return {
            "name": self.name,                 # Include the account holder's name.
            "account": self.account,           # Include the account number.
            "pin": self.pin,                   # Include the account PIN.
            "balance": self.balance,           # Include the current balance.
            "transactions": self.transactions  # Include the transaction history.
        }


class BankingApp:
    """Control the menu, account creation, login, and banking operations."""

    def __init__(self):
        # Display a welcome message when the banking application starts.
        print("Welcome to the Banking System")
        # Load all existing account records from the JSON file.
        self.data = load_accounts()
        # No customer is logged in when the application first starts.
        self.current_account = None

    def _find_account_index(self, account_number):
        """Find an account number and return its position in the account list."""
        # enumerate() gives each account both its position and its dictionary.
        for index, account in enumerate(self.data):
            # .get() safely reads the account number from the dictionary.
            if account.get("account") == account_number:
                # Return the position when the requested account is found.
                return index
        # Return None when no account has the supplied number.
        return None

    def save_current_account(self):
        """Update the logged-in account in the list and save all accounts."""
        # Do nothing if there is no logged-in account to save.
        if self.current_account is None:
            return

        # Find the position of the logged-in account in the account list.
        index = self._find_account_index(self.current_account.account)
        # Convert the logged-in account object into a dictionary.
        record = self.current_account.to_dict()

        # If the account is not in the list, add it as a new record.
        if index is None:
            self.data.append(record)
        else:
            # Otherwise replace the old record with the updated account details.
            self.data[index] = record

        # Write the complete updated account list to the JSON file.
        save_accounts(self.data)

    def create_account(self):
        """Collect a name and PIN, create a new account, and save it."""
        # Ask the customer for a name and remove extra spaces around it.
        name = input("Enter your name: ").strip()
        # Reject an empty name.
        if not name:
            # Explain that a name must be entered.
            print("Name cannot be empty.")
            # Leave this function without creating an account.
            return

        # Ask the customer to choose a four-digit PIN.
        pin = input("Set a 4-digit PIN: ").strip()
        # Check that the PIN contains exactly four digits.
        if not valid_pin(pin):
            # Explain the PIN requirement if the check fails.
            print("PIN must contain exactly 4 digits.")
            # Stop account creation when the PIN is invalid.
            return

        # Generate an account number that is not already in use.
        account_number = generate_account_number(self.data)
        # Store the new account details in a dictionary.
        new_account = {
            "name": name,                 # Save the customer's name.
            "account": account_number,    # Save the newly generated account number.
            "pin": pin,                   # Save the PIN entered by the customer.
            "balance": 0.0,               # New accounts start with a zero balance.
            "transactions": []            # New accounts have no transaction history.
        }

        # Add the new account dictionary to the application's account list.
        self.data.append(new_account)
        # Save the updated list so the new account remains after the program closes.
        save_accounts(self.data)
        # Display the new account number so the customer can use it to log in.
        print(f"\nAccount created successfully. Your account number is {account_number}.")
        # Remind the customer to keep the account number for future login.
        print("Keep this number safe. You will need it to log in.")

    def login(self):
        """Check the account number and PIN, then set the logged-in account."""
        # Ask for the account number and remove surrounding spaces.
        account_number = input("Enter your account number: ").strip()
        # Ask for the PIN and remove surrounding spaces.
        pin = input("Enter your PIN: ").strip()

        # Search the account list for the entered account number.
        index = self._find_account_index(account_number)
        # If the search returned None, the account number does not exist.
        if index is None:
            # Tell the user that no matching account was found.
            print("\nAccount not found.")
            # Stop the login process.
            return

        # Get the account dictionary from the list using its position.
        record = self.data[index]
        # Compare the entered PIN with the PIN saved for this account.
        if record.get("pin") != pin:
            # Tell the user that the PIN does not match.
            print("\nIncorrect PIN.")
            # Stop login without setting a current account.
            return

        # Create a BankAccount object using the saved account details.
        self.current_account = BankAccount(
            record["name"],                       # Pass the account holder's name.
            record["account"],                    # Pass the account number.
            record["pin"],                        # Pass the saved PIN.
            record.get("balance", 0.0),           # Use 0.0 if no balance is stored.
            record.get("transactions", [])        # Use an empty list if none is stored.
        )
        # Welcome the customer after successful login.
        print(f"\nWelcome back, {self.current_account.name}!")

    def _require_login(self):
        """Check whether a customer is logged in before a protected action."""
        # current_account is None when nobody has logged in.
        if self.current_account is None:
            # Tell the user that login is required for this option.
            print("\nPlease log in first.")
            # Return False so the calling method knows to stop.
            return False
        # Return True when an account is currently logged in.
        return True

    def transfer_money(self):
        """Transfer money from the logged-in account to another saved account."""
        # Stop the transfer if nobody is logged in.
        if not self._require_login():
            return

        # Ask for the account number that should receive the money.
        target_number = input("Enter recipient's account number: ").strip()
        # Prevent a customer from transferring money to their own account.
        if target_number == self.current_account.account:
            # Explain why this transfer is not allowed.
            print("\nYou cannot transfer money to your own account.")
            # Stop the transfer.
            return

        # Find the recipient's position in the account list.
        target_index = self._find_account_index(target_number)
        # Stop if the recipient account number does not exist.
        if target_index is None:
            # Tell the sender that the recipient could not be found.
            print("\nRecipient account not found.")
            # Stop the transfer.
            return

        try:
            # Ask for the transfer amount and convert the input into a decimal number.
            amount = float(input("Enter amount to transfer: "))
        except ValueError:
            # This runs if the user enters something that cannot be converted to a number.
            print("\nPlease enter a valid amount.")
            # Stop because the amount is not valid.
            return

        # Reject NaN, infinity, zero, and negative transfer amounts.
        if not math.isfinite(amount) or amount <= 0:
            # Explain that the transfer must be a positive finite amount.
            print("\nTransfer amount must be greater than zero.")
            # Stop without changing either account.
            return
        # Check that the sender has enough money for the transfer.
        if amount > self.current_account.balance:
            # Tell the sender that the available balance is too low.
            print("\nInsufficient balance.")
            # Stop without changing either account.
            return

        # Subtract the transfer amount from the sender's balance.
        self.current_account.balance -= amount
        # Record the outgoing transfer in the sender's transaction history.
        self.current_account.transactions.append(
            f"Transferred ${amount:.2f} to account {target_number}"
        )

        # Get the recipient's account dictionary using its position in self.data.
        recipient = self.data[target_index]
        # Add the transferred amount to the recipient's balance.
        recipient["balance"] += amount
        # Record the incoming transfer in the recipient's transaction history.
        recipient["transactions"].append(
            f"Received ${amount:.2f} from account {self.current_account.account}"
        )

        # Save the sender's updated account details in the account list and file.
        self.save_current_account()
        # Save the complete account list, including the recipient's updated balance.
        save_accounts(self.data)
        # Confirm that the transfer was completed.
        print(f"\nSuccessfully transferred ${amount:.2f} to account {target_number}.")

    def show_menu(self):
        """Display the list of actions the user can choose from."""
        # Print a line to make the menu easier to read.
        print("\n" + "=" * 32)
        # Display each available banking action and its menu number.
        print("1. Create Account")
        print("2. Login")
        print("3. Deposit")
        print("4. Withdraw")
        print("5. Check Balance")
        print("6. Show Transactions")
        print("7. Transfer Money")
        print("8. Change PIN")
        print("9. Exit")
        # Print a closing line underneath the menu.
        print("=" * 32)

    def run(self):
        """Keep the banking application running and respond to menu choices."""
        # Repeat the menu until the user selects the exit option.
        while True:
            # Display the available menu options.
            self.show_menu()
            # Ask the user to choose an option and remove surrounding spaces.
            choice = input("Enter your option (1-9): ").strip()

            # Option 1 creates a new bank account.
            if choice == "1":
                self.create_account()
            # Option 2 asks the customer to log in.
            elif choice == "2":
                self.login()
            # Option 3 handles a deposit.
            elif choice == "3":
                # Do not allow a deposit when nobody is logged in.
                if not self._require_login():
                    # Return to the menu if login is required.
                    continue
                try:
                    # Ask for the deposit amount and convert it to a decimal number.
                    amount = float(input("Enter deposit amount: "))
                    # Deposit the amount; save the account only if the deposit succeeds.
                    if self.current_account.deposit(amount):
                        self.save_current_account()
                except ValueError:
                    # Handle input that cannot be converted into a number.
                    print("Please enter a valid amount.")
            # Option 4 handles a withdrawal.
            elif choice == "4":
                # Require login before allowing a withdrawal.
                if not self._require_login():
                    # Return to the menu if the user is not logged in.
                    continue
                try:
                    # Ask for the withdrawal amount and convert it to a decimal number.
                    amount = float(input("Enter withdrawal amount: "))
                    # Withdraw the amount; save the account only if it succeeds.
                    if self.current_account.withdraw(amount):
                        self.save_current_account()
                except ValueError:
                    # Handle input that cannot be converted into a number.
                    print("Please enter a valid amount.")
            # Option 5 displays the logged-in customer's balance.
            elif choice == "5":
                # Check login first, then display the balance.
                if self._require_login():
                    self.current_account.check_balance()
            # Option 6 displays the logged-in customer's transaction history.
            elif choice == "6":
                # Check login first, then display the transactions.
                if self._require_login():
                    self.current_account.show_transactions()
            # Option 7 starts the money transfer process.
            elif choice == "7":
                self.transfer_money()
            # Option 8 allows the logged-in customer to change their PIN.
            elif choice == "8":
                # Require login before changing a PIN.
                if not self._require_login():
                    # Return to the menu when nobody is logged in.
                    continue
                # Ask the customer to enter a new PIN.
                new_pin = input("Enter your new 4-digit PIN: ").strip()
                # Change the PIN and save the account only when the new PIN is valid.
                if self.current_account.change_pin(new_pin):
                    self.save_current_account()
            # Option 9 closes the application.
            elif choice == "9":
                # Display a closing message before leaving the loop.
                print("Thank you for using the Banking System.")
                # Stop the while loop and end the application.
                break
            else:
                # Handle any menu option other than the numbers 1 through 9.
                print("Invalid choice. Please choose a number from 1 to 9.")


# This condition is True only when this file is run directly, not imported.
if __name__ == "__main__":
    # Create the banking application object; __init__ runs at this point.
    app = BankingApp()
    # Start the menu loop and allow the user to use the banking features.
    app.run()
