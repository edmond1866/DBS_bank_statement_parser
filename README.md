# OCBC DBS Statement Parser

A Python tool to parse bank statements from PDF files, specifically designed for OCBC and DBS statements but potentially compatible with other banks.

## About this fork

This is a fork of [seahyc/bank_statement_parser](https://github.com/seahyc/bank_statement_parser) by Seah Ying Cong. The parsing logic is unchanged; the fork brings it up to date so that it runs on current Python and library versions:

- **Python 3.11 or newer.** The original release only installs on Python 3.7 and 3.8, which no longer receive security updates.
- **Current libraries.** The 25 exact version pins are replaced by 5 direct dependencies with minimum versions (camelot-py, pandas, pdfminer.six, pycountry, pypdf). The minimums for pypdf and pdfminer.six include fixes for known vulnerabilities triggered by malicious PDF files.
- **Installs on Apple Silicon Macs.** `pdftopng` and `ghostscript` are no longer required. Only camelot's image-based "lattice" mode uses them, and this parser uses the text-based "stream" mode.
- **pandas 3 fix.** Header detection no longer fails on blank table cells.
- **Corrected usage commands** in this README (the module name uses underscores, not hyphens).

All 127 of the original tests pass on Python 3.11 and 3.13. Version numbering continues from the original: this fork starts at 0.3.0.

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
ocbc_dbs_statement_parser <pdf_path> [--debug] [--verify] [--help]
```

or

```
python -m ocbc_dbs_statement_parser.cli <pdf_path> [--debug] [--verify] [--help]
```

## Features

- Extracts transactions from bank account and credit card statements
- Supports various date formats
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