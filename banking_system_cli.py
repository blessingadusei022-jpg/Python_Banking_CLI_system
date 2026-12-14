import os
import json
import random
import math

BANK_FILE = "bank.json"


def load_accounts():
    if not os.path.exists(BANK_FILE):
        return []

    try:
        with open(BANK_FILE, "r") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_accounts(data):
    with open(BANK_FILE, "w") as file:
        json.dump(data, file, indent=4)


def generate_account_number(existing_data):
    existing_numbers = {account["account"] for account in existing_data}
    while True:
        number = str(random.randint(100000, 999999))
        if number not in existing_numbers:
            return number


def valid_pin(pin):
    return pin.isdigit() and len(pin) == 4


class BankAccount:
    def __init__(self, name, account, pin, balance=0, transactions=None):
        self.name = name
        self.account = account
        self.pin = pin
        self.balance = balance
        self.transactions = transactions if transactions is not None else []

    def deposit(self, amount):
        if not math.isfinite(amount) or amount <= 0:
            print("\nInvalid deposit amount.")
            return False

        self.balance += amount
        self.transactions.append(f"Deposited ${amount:.2f}")
        print(f"\nSuccessfully deposited ${amount:.2f}")
        return True

    def withdraw(self, amount):
        if not math.isfinite(amount) or amount <= 0:
            print("\nInvalid withdrawal amount.")
            return False
        if amount > self.balance:
            print("\nInsufficient balance.")
            return False

        self.balance -= amount
        self.transactions.append(f"Withdrawn ${amount:.2f}")
        print(f"\nSuccessfully withdrawn ${amount:.2f}")
        return True

    def check_balance(self):
        print(f"\nCurrent balance: ${self.balance:.2f}")

    def show_transactions(self):
        print("\nTransaction History:")
        if not self.transactions:
            print("No transactions have been made yet.")
        else:
            for transaction in self.transactions:
                print(transaction)

    def change_pin(self, new_pin):
        if not valid_pin(new_pin):
            print("PIN must contain exactly 4 digits.")
            return False

        self.pin = new_pin
        print("\nPIN changed successfully.")
        return True

    def to_dict(self):
        return {
            "name": self.name,
            "account": self.account,
            "pin": self.pin,
            "balance": self.balance,
            "transactions": self.transactions
        }


class BankingApp:
    def __init__(self):
        print("Welcome to the Banking System")
        self.data = load_accounts()
        self.current_account = None

    def _find_account_index(self, account_number):
        for index, account in enumerate(self.data):
            if account.get("account") == account_number:
                return index
        return None

    def save_current_account(self):
        if self.current_account is None:
            return

        index = self._find_account_index(self.current_account.account)
        record = self.current_account.to_dict()

        if index is None:
            self.data.append(record)
        else:
            self.data[index] = record

        save_accounts(self.data)

    def create_account(self):
        name = input("Enter your name: ").strip()
        if not name:
            print("Name cannot be empty.")
            return

        pin = input("Set a 4-digit PIN: ").strip()
        if not valid_pin(pin):
            print("PIN must contain exactly 4 digits.")
            return

        account_number = generate_account_number(self.data)
        new_account = {
            "name": name,
            "account": account_number,
            "pin": pin,
            "balance": 0.0,
            "transactions": []
        }

        self.data.append(new_account)
        save_accounts(self.data)
        print(f"\nAccount created successfully. Your account number is {account_number}.")
        print("Keep this number safe. You will need it to log in.")

    def login(self):
        account_number = input("Enter your account number: ").strip()
        pin = input("Enter your PIN: ").strip()

        index = self._find_account_index(account_number)
        if index is None:
            print("\nAccount not found.")
            return

        record = self.data[index]
        if record.get("pin") != pin:
            print("\nIncorrect PIN.")
            return

        self.current_account = BankAccount(
            record["name"],
            record["account"],
            record["pin"],
            record.get("balance", 0.0),
            record.get("transactions", [])
        )
        print(f"\nWelcome back, {self.current_account.name}!")

    def _require_login(self):
        if self.current_account is None:
            print("\nPlease log in first.")
            return False
        return True

    def transfer_money(self):
        if not self._require_login():
            return

        target_number = input("Enter recipient's account number: ").strip()
        if target_number == self.current_account.account:
            print("\nYou cannot transfer money to your own account.")
            return

        target_index = self._find_account_index(target_number)
        if target_index is None:
            print("\nRecipient account not found.")
            return

        try:
            amount = float(input("Enter amount to transfer: "))
        except ValueError:
            print("\nPlease enter a valid amount.")
            return

        if not math.isfinite(amount) or amount <= 0:
            print("\nTransfer amount must be greater than zero.")
            return
        if amount > self.current_account.balance:
            print("\nInsufficient balance.")
            return

        self.current_account.balance -= amount
        self.current_account.transactions.append(
            f"Transferred ${amount:.2f} to account {target_number}"
        )

        recipient = self.data[target_index]
        recipient["balance"] += amount
        recipient["transactions"].append(
            f"Received ${amount:.2f} from account {self.current_account.account}"
        )

        self.save_current_account()
        save_accounts(self.data)
        print(f"\nSuccessfully transferred ${amount:.2f} to account {target_number}.")

    def show_menu(self):
        print("\n" + "=" * 32)
        print("1. Create Account")
        print("2. Login")
        print("3. Deposit")
        print("4. Withdraw")
        print("5. Check Balance")
        print("6. Show Transactions")
        print("7. Transfer Money")
        print("8. Change PIN")
        print("9. Exit")
        print("=" * 32)

    def run(self):
        while True:
            self.show_menu()
            choice = input("Enter your option (1-9): ").strip()

            if choice == "1":
                self.create_account()
            elif choice == "2":
                self.login()
            elif choice == "3":
                if not self._require_login():
                    continue
                try:
                    amount = float(input("Enter deposit amount: "))
                    if self.current_account.deposit(amount):
                        self.save_current_account()
                except ValueError:
                    print("Please enter a valid amount.")
            elif choice == "4":
                if not self._require_login():
                    continue
                try:
                    amount = float(input("Enter withdrawal amount: "))
                    if self.current_account.withdraw(amount):
                        self.save_current_account()
                except ValueError:
                    print("Please enter a valid amount.")
            elif choice == "5":
                if self._require_login():
                    self.current_account.check_balance()
            elif choice == "6":
                if self._require_login():
                    self.current_account.show_transactions()
            elif choice == "7":
                self.transfer_money()
            elif choice == "8":
                if not self._require_login():
                    continue
                new_pin = input("Enter your new 4-digit PIN: ").strip()
                if self.current_account.change_pin(new_pin):
                    self.save_current_account()
            elif choice == "9":
                print("Thank you for using the Banking System.")
                break
            else:
                print("Invalid choice. Please choose a number from 1 to 9.")


if __name__ == "__main__":
    app = BankingApp()
    app.run()
