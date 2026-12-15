# OCBC DBS Statement Parser

A Python tool to parse bank statements from PDF files, specifically designed for OCBC and DBS statements but potentially compatible with other banks.

## About this fork

This is a fork of [seahyc/bank_statement_parser](https://github.com/seahyc/bank_statement_parser) by Seah Ying Cong. It brings the parser up to date with current Python and library versions, and adds statement-level details for DBS/POSB statements.

**Statement details and fixes (0.4.0)**

- **One section per account or card.** Each account in a DBS/POSB consolidated statement, and each card in a DBS credit card statement, gets its own name, number and transactions. Balances are checked per account or card with `--verify`.
- **Statement date** in a `statement` section.
- **Masked numbers.** Account and card numbers show only their last 4 digits (e.g. `****789-0`).
- **`--date-format` option**, e.g. `--date-format "%Y-%m-%d"` for `2026-09-30`.
- **Correct year for December purchases on January statements.**
- **PDFs that forbid text extraction** (common for bank statements) are read through a temporary unrestricted copy that is deleted afterwards.
- **Credit card fixes:** a card listed after the first one is no longer missed, and a page that camelot returns twice is counted once.
- **Cleaner descriptions:** "Balance Carried Forward" and the next account's heading no longer get appended to the last transaction.

**Updated for current Python and libraries (0.3.0)**

- **Python 3.11 or newer.** The original release only installs on Python 3.7 and 3.8, which no longer receive security updates.
- **Current libraries.** The 25 exact version pins are replaced by 5 direct dependencies with minimum versions (camelot-py, pandas, pdfminer.six, pycountry, pypdf). The minimums for pypdf and pdfminer.six include fixes for known vulnerabilities triggered by malicious PDF files.
- **Installs on Apple Silicon Macs.** `pdftopng` and `ghostscript` are no longer required. Only camelot's image-based "lattice" mode uses them, and this parser uses the text-based "stream" mode.
- **pandas 3 fix.** Header detection no longer fails on blank table cells.
- **Corrected usage commands** in this README (the module name uses underscores, not hyphens).

All 127 of the original tests pass on Python 3.11 and 3.13, along with new tests that use invented statements in `tests/fixtures`. Version numbering continues from the original.

## Requirements

- Python 3.11 or newer

# Installation

Install it from GitHub:

```
pip install git+https://github.com/edmond1866/DBS_bank_statement_parser.git
```

or if you're running it from source:

```
pip install -e .
```

(The `ocbc-dbs-statement-parser` package on PyPI is the original 0.2.1 release, which only installs on Python 3.7 or 3.8.)

# Usage

```
ocbc_dbs_statement_parser <pdf_path> [--verify] [--date-format FORMAT] [--debug] [--help]
```

or

```
python -m ocbc_dbs_statement_parser.cli <pdf_path> [--verify] [--date-format FORMAT] [--debug] [--help]
```

- `--verify` adds a balance check for each account or card.
- `--date-format` sets the format of dates as a Python [strftime](https://docs.python.org/3/library/datetime.html#strftime-and-strptime-format-codes) pattern. The default is `"%d %B %Y"` (`30 September 2026`); `"%Y-%m-%d"` gives `2026-09-30`.

The result is printed as JSON. To save it, add `> statement.json` to the command.

## Output

```json
{
  "statement": {"type": "bank_account", "statement_date": "2026-09-30"},
  "accounts": [
    {
      "account_name": "DBS Multiplier Account",
      "account_number": "****789-0",
      "transactions": [
        {"Date": "2026-09-01", "Description": "NETS Transaction ...", "Withdrawal": -120.0, "Deposit": 0, "Balance": 9880.0}
      ],
      "verification_data": {"starting_balance": 10000.0, "ending_balance_from_file": 10150.0, "balance_matches": true}
    }
  ]
}
```

For credit card statements, `type` is `credit_card`, each card is one entry in `accounts`, and each transaction has `Date`, `Description` and `Amount` (charges negative, credits positive). `verification_data` checks the card's previous balance plus charges minus credits against the card's statement total. `verification_data` only appears with `--verify`.

From Python:

```python
from ocbc_dbs_statement_parser.main import parse_bank_statement

result = parse_bank_statement("statement.pdf", verify=True, date_format="%Y-%m-%d")
```

To turn a saved JSON file into a CSV with one row per transaction:

```
python -c "import json,sys,pandas as pd; d=json.load(open(sys.argv[1])); pd.DataFrame([{'Account': a['account_name'], 'Account No': a['account_number'], **t} for a in d['accounts'] for t in a['transactions']]).to_csv(sys.argv[2], index=False)" statement.json statement.csv
```

## Features

- Extracts transactions from bank account and credit card statements
- Groups them by account or card, with masked account and card numbers and the statement date
- Supports various date formats, with a choice of output date format
- Verifies transaction totals
- Debug mode for detailed output

## Development

### Setup

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`

### Testing

To run tests using pytest, execute the following command:

```
pytest tests/test_main.py
```

### Push releases

```
bumpversion patch|minor|major
git push && git push --tags
```

## Dependencies

The main dependencies for this project are:

- camelot-py
- pandas
- pdfminer.six
- pycountry
- pypdf

For a complete list of dependencies, please refer to the `requirements.txt` file.

## License

This project is licensed under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.