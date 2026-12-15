"""
Tests for statement-level details: account/card sections, masked numbers and
statement dates. The line-level tests use lines in the layout of real DBS
statements; the end-to-end tests use the invented PDFs in tests/fixtures.
"""
import os

import pandas as pd
import pytest

import ocbc_dbs_statement_parser.main as parser_main
from ocbc_dbs_statement_parser.main import (
    extract_credit_card_sections_from_text,
    find_account_header,
    find_statement_date_in_text,
    mask_account_number,
    parse_bank_statement,
    split_tables_by_account,
)

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


@pytest.mark.parametrize("number, expected", [
    ("123-456789-0", "****789-0"),
    ("987-65432-1", "****432-1"),
    ("4119 1100 1234 5678", "****5678"),
    ("1234", "1234"),
    (None, None),
])
def test_mask_account_number(number, expected):
    assert mask_account_number(number) == expected


def test_find_account_header_separate_cells():
    row = pd.Series(["", "DBS Multiplier Account", "", "", "", "Account No. 123-456789-0"])
    assert find_account_header(row) == ("DBS Multiplier Account", "123-456789-0")


def test_find_account_header_single_cell():
    row = pd.Series(["DBS Multiplier Account Account No. 123-456789-0", ""])
    assert find_account_header(row) == ("DBS Multiplier Account", "123-456789-0")


def test_find_account_header_ignores_summary_heading_and_footer():
    assert find_account_header(pd.Series(["Account", "Account No.", "Balance"])) is None
    assert find_account_header(pd.Series(["GST Reg No: MR-0000000-0"])) is None


def test_split_tables_by_account_continues_and_splits():
    page2 = pd.DataFrame([
        ["", "Transaction Details as at 30 Sep 2026", ""],
        ["DBS Multiplier Account", "", "Account No. 123-456789-0"],
        ["Date", "Description", "Balance"],
    ])
    page3 = pd.DataFrame([
        ["DBS Multiplier Account", "", "Account No. 123-456789-0"],
        ["Date", "Description", "Balance"],
        ["POSB Savings Account", "", "Account No. 987-65432-1"],
        ["Date", "Description", "Balance"],
    ])
    sections = split_tables_by_account([page2, page3])
    assert [(s["name"], s["number"]) for s in sections] == [
        (None, None),
        ("DBS Multiplier Account", "123-456789-0"),
        ("POSB Savings Account", "987-65432-1"),
    ]
    assert len(sections[1]["tables"]) == 2  # page 2 and its continuation on page 3


@pytest.mark.parametrize("text, expected", [
    # credit card: header row, values on the next line
    ("STATEMENT DATE CREDIT LIMIT MINIMUM PAYMENT PAYMENT DUE DATE\n15 Sep 2026 $20,000.00 $50.00 05 Oct 2026",
     ("15 Sep 2026", "2026")),
    ("STATEMENT DATE: 23 May 2024", ("23 May 2024", "2024")),
    # consolidated statement
    ("Consolidated Statement\nAccount Summary as at 30 Sep 2026\nDeposits", ("30 Sep 2026", "2026")),
    ("nothing here", (None, None)),
])
def test_find_statement_date_in_text(text, expected):
    assert find_statement_date_in_text(text) == expected


CARD_TEXT = """MR JOHN TAN
STATEMENT DATE CREDIT LIMIT MINIMUM PAYMENT PAYMENT DUE DATE
15 Sep 2026 $20,000.00 $50.00 05 Oct 2026
DATE DESCRIPTION AMOUNT (S$)
DBS ALTITUDE VISA SIGNATURE CARD NO.: 4119 1100 1234 5678
PREVIOUS BALANCE 1,200.00
05 SEP PAYMENT VIA IBANKING DR12345678901234567
REF NO: 12345678901234567890123
1,200.00 CR
NEW TRANSACTIONS JOHN TAN
16 AUG BUS/MRT 123456789 5.20
18 AUG ABC.SAMPLESHOP         1234567890    SG 188.00
DBS Cards P.O. Box 000 S(000000)
Hotline: 1800 000 0000
1 of 2
Credit Cards
  Statement of Account
02 SEP SAMPLE LIMITED         ABC DEF      GB
U. S. DOLLAR 20.00
27.10
12 SEP REFUND SAMPLE STORE 10.00 CR
SUB-TOTAL: 1,410.30
TOTAL: 210.30
Your Amount due will be deducted from bank account 1234567890. Next deduction date: 05 Oct 2026
MARY TAN DBS LIVE FRESH CARD NO.: 5420 2222 3333 4444
PREVIOUS BALANCE 300.00
05 SEP PAYMENT VIA IBANKING DR99999999999999999
REF NO: 99999999999999999999999
300.00 CR
NEW TRANSACTIONS MARY TAN
20 AUG BOOK.COM SINGAPORE SG 42.00
SUB-TOTAL: 42.00
22 AUG CASHBACK REBATE 2.00 CR
TOTAL: 40.00
GRAND TOTAL FOR ALL CARD ACCOUNTS: 250.30
CARD NUMBER BALANCE AS OF THIS STATEMENT
15 SEP 2026
"""


def test_card_sections_from_text():
    cards = extract_credit_card_sections_from_text([CARD_TEXT], "2026", "%Y-%m-%d", 9)
    assert [(c["name"], c["number"]) for c in cards] == [
        ("DBS ALTITUDE VISA SIGNATURE", "4119 1100 1234 5678"),
        ("MARY TAN DBS LIVE FRESH", "5420 2222 3333 4444"),
    ]
    first, second = cards
    assert first["previous_balance"] == 1200.0 and first["statement_total"] == 210.30
    assert [(t["Date"], t["Amount"]) for t in first["transactions"]] == [
        ("2026-09-05", 1200.0),   # payment: amount on the line after REF NO
        ("2026-08-16", -5.2),
        ("2026-08-18", -188.0),   # reference number in the description is not the amount
        ("2026-09-02", -27.1),    # foreign currency: SGD amount on its own line
        ("2026-09-12", 10.0),     # credit
    ]
    assert first["transactions"][0]["Description"].startswith("PAYMENT VIA IBANKING")
    assert "U. S. DOLLAR 20.00" in first["transactions"][3]["Description"]
    assert [t["Amount"] for t in second["transactions"]] == [300.0, -42.0, 2.0]
    assert second["statement_total"] == 40.0


def test_card_sections_none_without_card_header():
    assert extract_credit_card_sections_from_text(["16 AUG SOMETHING 5.20"], "2026") == []


def test_end_to_end_bank():
    result = parse_bank_statement(os.path.join(FIXTURES, "mock_bank.pdf"), verify=True, date_format="%Y-%m-%d")
    assert result["statement"] == {"type": "bank_account", "statement_date": "2026-09-30"}
    accounts = result["accounts"]
    assert [(a["account_name"], a["account_number"]) for a in accounts] == [
        ("DBS Multiplier Account", "****789-0"),
        ("POSB Savings Account", "****432-1"),
    ]
    assert [len(a["transactions"]) for a in accounts] == [5, 3]
    assert all(a["verification_data"]["balance_matches"] for a in accounts)
    descriptions = " ".join(t["Description"] for a in accounts for t in a["transactions"])
    assert "Balance Carried Forward" not in descriptions
    assert "Account No" not in descriptions


def test_end_to_end_bank_counts_duplicate_tables_once(monkeypatch):
    original = parser_main.extract_tables
    monkeypatch.setattr(parser_main, "extract_tables", lambda path: [t for t in original(path) for _ in (0, 1)])
    result = parse_bank_statement(os.path.join(FIXTURES, "mock_bank.pdf"), verify=True)
    assert [len(a["transactions"]) for a in result["accounts"]] == [5, 3]


def test_end_to_end_card():
    result = parse_bank_statement(os.path.join(FIXTURES, "mock_card.pdf"), verify=True, date_format="%Y-%m-%d")
    assert result["statement"] == {"type": "credit_card", "statement_date": "2026-09-15"}
    accounts = result["accounts"]
    assert [a["account_number"] for a in accounts] == ["****5678", "****4444"]
    assert [len(a["transactions"]) for a in accounts] == [7, 3]
    assert all(a["verification_data"]["balance_matches"] for a in accounts)


def test_end_to_end_card_january_statement_dates_december_in_previous_year():
    result = parse_bank_statement(os.path.join(FIXTURES, "mock_card_jan.pdf"), date_format="%Y-%m-%d")
    dates = [t["Date"] for t in result["accounts"][0]["transactions"]]
    assert "2026-12-16" in dates and "2027-01-10" in dates
    assert not any(d.startswith("2027-12") for d in dates)


def test_default_date_format_unchanged():
    result = parse_bank_statement(os.path.join(FIXTURES, "mock_bank.pdf"))
    assert result["statement"]["statement_date"] == "30 September 2026"
    assert result["accounts"][0]["transactions"][0]["Date"] == "01 September 2026"
    assert "verification_data" not in result["accounts"][0]
