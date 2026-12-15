"""
Mock DBS statements for the tests, following the layout of real DBS/POSB consolidated
and DBS credit card statements. All names, numbers and amounts are invented.
Regenerate with: pip install reportlab && python tests/fixtures/make_mocks.py
"""
import os

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT = "Co. Reg. No. 000000000X GST Reg No: MR-0000000-0 | POSB Co. Reg. No. 000000000X"


def bank(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica", 8)

    # ---- page 1: summary
    y = 800
    for line in ["Consolidated Statement", "MR JOHN TAN", "12 SAMPLE ROAD", "#01-01 SAMPLE TOWER", "SINGAPORE 123456",
                 "Account Summary as at 30 Sep 2026", "Deposits"]:
        c.drawString(40, y, line); y -= 14
    for x, t in [(40, "Account"), (200, "Account No."), (330, "Balance")]:
        c.drawString(x, y, t)
    y -= 14
    for x, t in [(40, "DBS Multiplier Account"), (200, "123-456789-0"), (330, "SGD 10,150.00")]:
        c.drawString(x, y, t)
    y -= 14
    for x, t in [(40, "POSB Savings Account"), (200, "987-65432-1"), (330, "SGD 2,060.00")]:
        c.drawString(x, y, t)
    c.drawString(40, 60, "Account Summary as of 30 Sep 2026 Page 1 of 3")
    c.drawString(40, 45, FOOT)
    c.showPage()

    cols = [60, 160, 340, 420, 500]
    RIGHT = [0, 0, 380, 450, 560]

    def section_header(y, name, number):
        c.drawString(60, y, name)
        c.drawString(450, y, f"Account No. {number}")
        y -= 16
        for i, (x, t) in enumerate(zip(cols, ["Date", "Description", "Withdrawal (-)", "Deposit (+)", "Balance"])):
            if i >= 2:
                c.drawRightString(RIGHT[i], y, t)
            else:
                c.drawString(x, y, t)
        return y - 16

    def rows(y, data):
        for r in data:
            for i, (x, t) in enumerate(zip(cols, r)):
                if t:
                    if i >= 2:
                        c.drawRightString(RIGHT[i], y, t)
                    else:
                        c.drawString(x, y, t)
            y -= 14
        return y

    # ---- page 2: first account
    c.setFont("Helvetica", 8)
    c.drawString(130, 800, "Transaction Details as at 30 Sep 2026")
    c.drawString(60, 786, "Deposits")
    y = section_header(770, "DBS Multiplier Account", "123-456789-0")
    y = rows(y, [
        ("", "CURRENCY: SINGAPORE DOLLAR", "", "", ""),
        ("", "Balance Brought Forward", "", "", "SGD 10,000.00"),
        ("01/09/2026", "NETS Transaction", "120.00", "", "9,880.00"),
        ("", "12345678,ABC FOOD COURT", "", "", ""),
        ("05/09/2026", "Salary Credit Payment", "", "3,000.00", "12,880.00"),
        ("", "ACME PTE LTD", "", "", ""),
        ("10/09/2026", "Debit Card Transaction", "45.50", "", "12,834.50"),
        ("", "SAMPLE SHOP SINGAPORE SG 08SEP", "", "", ""),
        ("", "Balance Carried Forward", "", "", "SGD 12,834.50"),
    ])
    c.drawString(60, 60, "Transaction Details as of 30 Sep 2026  Page 2 of 3")
    c.drawString(40, 45, FOOT)
    c.showPage()

    # ---- page 3: first account continued, then second account
    c.setFont("Helvetica", 8)
    y = section_header(800, "DBS Multiplier Account", "123-456789-0")
    y = rows(y, [
        ("", "Balance Brought Forward", "", "", "SGD 12,834.50"),
        ("20/09/2026", "Funds Transfer", "2,700.00", "", "10,134.50"),
        ("", "TO: JANE TAN", "", "", ""),
        ("30/09/2026", "Interest Earned", "", "15.50", "10,150.00"),
        ("", "Balance Carried Forward", "", "", "SGD 10,150.00"),
    ])
    y -= 20
    y = section_header(y, "POSB Savings Account", "987-65432-1")
    y = rows(y, [
        ("", "CURRENCY: SINGAPORE DOLLAR", "", "", ""),
        ("", "Balance Brought Forward", "", "", "SGD 2,000.00"),
        ("15/09/2026", "Cash Deposit", "", "100.00", "2,100.00"),
        ("28/09/2026", "NETS Transaction", "40.00", "", "2,060.00"),
        ("", "SAMPLE MART", "", "", ""),
        ("30/09/2026", "Interest Earned", "", "0.00", "2,060.00"),
    ])
    c.drawString(130, y - 6, "Total Balance Carried Forward in SGD:")
    c.drawRightString(550, y - 6, "12,210.00")
    c.drawString(60, 60, "Transaction Details as of 30 Sep 2026  Page 3 of 3")
    c.drawString(40, 45, FOOT)
    c.save()


def card(path, statement_date="15 Sep 2026", prev_month="AUG", cur_month="SEP"):
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica", 8)
    y = 800
    for line in ["MR JOHN TAN", "12 SAMPLE ROAD", "#01-01 SAMPLE TOWER", "SINGAPORE 123456"]:
        c.drawString(40, y, line); y -= 14
    c.drawString(40, y, "STATEMENT DATE   CREDIT LIMIT   MINIMUM PAYMENT   PAYMENT DUE DATE"); y -= 14
    c.drawString(40, y, f"{statement_date}   $20,000.00   $50.00   05 Oct 2026"); y -= 20
    c.drawString(40, y, "Co. Reg. No. 000000000X"); y -= 20

    cols = [40, 100, 480]

    def line(y, d, desc, amt=""):
        if d: c.drawString(cols[0], y, d)
        if desc: c.drawString(cols[1], y, desc)
        if amt: c.drawRightString(540, y, amt)
        return y - 13

    c.drawString(40, y, "DATE"); c.drawString(100, y, "DESCRIPTION"); c.drawRightString(540, y, "AMOUNT (S$)"); y -= 14
    c.drawString(40, y, "DBS ALTITUDE VISA SIGNATURE CARD NO.: 4119 1100 1234 5678"); y -= 14
    y = line(y, "", "PREVIOUS BALANCE", "1,200.00")
    y = line(y, f"05 {cur_month}", "PAYMENT - DBS INTERNET/WIRELESS")
    y = line(y, "", "REF NO: 12345678901234567890123")
    y = line(y, "", "", "1,200.00 CR")
    y = line(y, "", "NEW TRANSACTIONS JOHN TAN")
    y = line(y, f"16 {prev_month}", "BUS/MRT 123456789", "5.20")
    y = line(y, f"18 {prev_month}", "SAMPLE RESTAURANT SINGAPORE SG", "88.00")
    y = line(y, f"30 {prev_month}", "GRAB* A-8X1YZ SINGAPORE SG", "15.30")
    c.drawString(40, 70, "DBS Cards P.O. Box 360 S(912312)")
    c.drawString(40, 58, "Hotline: 1800 111 1111")
    c.drawString(40, 46, "1 of 2")
    c.showPage()

    c.setFont("Helvetica", 8)
    y = 800
    c.drawString(40, y, "Credit Cards"); y -= 12
    c.drawString(40, y, "Statement of Account"); y -= 16
    y = line(y, f"02 {cur_month}", "SAMPLE ONLINE LIMITED LONDON GB")
    y = line(y, "", "U. S. DOLLAR 20.00")
    y = line(y, "", "", "27.10")
    y = line(y, f"10 {cur_month}", "SAMPLE SUPERMARKET SINGAPORE SG", "60.40")
    y = line(y, f"12 {cur_month}", "REFUND SAMPLE STORE", "10.00 CR")
    y = line(y, "", "SUB-TOTAL:", "186.00")
    y = line(y, "", "TOTAL:", "186.00")
    c.drawString(40, y, "Your Amount due will be deducted from bank account 1234567890. Next deduction date: 05 Oct 2026"); y -= 18
    c.drawString(40, y, "MARY TAN DBS LIVE FRESH CARD NO.: 5420 2222 3333 4444"); y -= 14
    y = line(y, "", "PREVIOUS BALANCE", "300.00")
    y = line(y, f"05 {cur_month}", "PAYMENT - DBS INTERNET/WIRELESS")
    y = line(y, "", "REF NO: 99999999999999999999999")
    y = line(y, "", "", "300.00 CR")
    y = line(y, "", "NEW TRANSACTIONS MARY TAN")
    y = line(y, f"20 {prev_month}", "BOOK.COM SINGAPORE SG", "42.00")
    y = line(y, "", "SUB-TOTAL:", "42.00")
    y = line(y, f"22 {prev_month}", "CASHBACK REBATE", "2.00 CR")
    y = line(y, "", "TOTAL:", "40.00")
    c.drawString(40, y, "GRAND TOTAL FOR ALL CARD ACCOUNTS: 226.00"); y -= 18
    c.drawString(40, y, "CARD NUMBER   BALANCE AS OF THIS STATEMENT")
    c.drawString(40, 46, "2 of 2")
    c.save()


if __name__ == "__main__":
    bank(os.path.join(HERE, "mock_bank.pdf"))
    card(os.path.join(HERE, "mock_card.pdf"))
    card(os.path.join(HERE, "mock_card_jan.pdf"), statement_date="15 Jan 2027", prev_month="DEC", cur_month="JAN")
    print("ok")
