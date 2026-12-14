# Python Banking CLI System

A Python command-line banking simulation that demonstrates basic account management and transaction handling. Users can create accounts, log in, deposit and withdraw money, check balances, view transaction history, change their PIN, and transfer money between accounts.

> **Educational project only:** This application is for learning Python. It stores PINs as plain text in a local JSON file and does not use production banking security. Do not use real personal information, real PINs, or real money with this program.

## Features

- Create a bank account with a generated account number.
- Log in using an account number and a 4-digit PIN.
- Deposit money.
- Withdraw money while checking the available balance.
- View the current account balance.
- View transaction history.
- Transfer money to another account in the local application.
- Change the account PIN.
- Save account details and transactions in a JSON file.
- Validate names, PINs, and transaction amounts.

## Technologies

- Python 3
- Object-oriented programming (OOP)
- Built-in modules: `json`, `os`, `random`, and `math`

No external packages are required.

## How to Run

1. Install Python 3.
2. Clone this repository:

   ```bash
   git clone https://github.com/blessingadusei022-jpg/Python_Banking_CLI_system.git
   ```

3. Open the project folder:

   ```bash
   cd Python_Banking_CLI_system
   ```

4. Run the application:

   ```bash
   python banking_system_cli.py
   ```

## Main Menu

When the application starts, it displays these options:

1. Create Account
2. Login
3. Deposit
4. Withdraw
5. Check Balance
6. Show Transactions
7. Transfer Money
8. Change PIN
9. Exit

Create an account first, then log in with the generated account number and the PIN you selected to use the account features.

## Data Storage

Account information is saved locally in `bank.json`. The file stores account names, account numbers, PINs, balances, and transaction history.

Keep in mind that this is a local learning application. The JSON file is not encrypted, and the program does not provide the security, reliability, or audit controls required by a real financial system.

## Concepts Practised

- Classes, objects, and methods
- Functions and conditionals
- Loops and menu-driven programs
- Lists and dictionaries
- Input validation and exception handling
- JSON file handling
- Updating and searching records
- Basic transaction logic

## Future Improvements

- Hash PINs instead of storing them as plain text.
- Add automated tests for deposits, withdrawals, and transfers.
- Improve data validation when loading account records.
- Separate account, storage, and menu logic into different files.

---

This project is intended for Python practice and demonstration of basic object-oriented programming.
