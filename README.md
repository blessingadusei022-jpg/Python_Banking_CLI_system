# Python Banking CLI System

A Python command-line banking simulation for practising object-oriented programming, validation, JSON persistence, and basic transaction logic.

> **Educational project only:** This is not real banking software. It does not provide production authentication, encryption at rest, database transactions, audit controls, or regulatory safeguards. Never use real personal information, real PINs, or real money with it.

## Features

- Create accounts with unique six-digit account numbers.
- Log in using an account number and a four-digit PIN.
- Deposit and withdraw money with amount validation.
- Check balances and view transaction history.
- Transfer money between accounts in the local application.
- Change account PINs.
- Store account records in a local JSON file.
- Hash new PINs using salted PBKDF2-HMAC-SHA256.
- Upgrade old plain-text PIN records after a successful login.
- Use Python's Decimal type for exact two-decimal-place money calculations.
- Save JSON using a temporary file and atomic replacement.
- Include automated tests using Python's built-in unittest module.

## Requirements

- Python 3.10 or newer.
- No third-party packages are required.

## Run the application

1. Clone this repository:

   ```bash
   git clone https://github.com/blessingadusei022-jpg/Python_Banking_CLI_system.git
   ```

2. Open the project folder:

   ```bash
   cd Python_Banking_CLI_system
   ```

3. Start the program:

   ```bash
   python banking_system_cli.py
   ```

## Run the tests

Run this command from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover PIN hashing and legacy migration, PIN validation, exact money calculations, withdrawal limits, JSON persistence, and corrupt JSON handling.

## Data storage

The application creates `bank.json` in the current working directory. New PINs are stored as salted PBKDF2 hashes instead of plain text. Existing records containing the old `pin` field are upgraded after a successful login.

Balances are stored as decimal strings to preserve cents. If the JSON file is malformed, the application stops with an error rather than silently treating it as empty and potentially overwriting recoverable data.

For testing or a separate local data file, set the `BANK_FILE` environment variable before starting the program.

## Main menu

1. Create Account
2. Login
3. Deposit
4. Withdraw
5. Check Balance
6. Show Transactions
7. Transfer Money
8. Change PIN
9. Exit

## Concepts practised

- Classes, objects, and methods
- Functions and input validation
- Salted PIN hashing with PBKDF2
- Decimal arithmetic for money
- JSON file handling and atomic replacement
- Lists, dictionaries, and record updates
- Unit testing with unittest
- Error handling and legacy-data migration

## Security limitations

Hashing PINs improves credential storage, but it does not make this a production banking system. Four-digit PINs have low entropy, the local JSON file is not encrypted, and the application does not implement account lockout, secure multi-user infrastructure, server-side authorization, or database transaction guarantees. This repository is strictly a learning project.
