"""Test the four transaction layouts, dispatcher, and merged-file reader."""

import pytest

from error_log import FatalBackEndError
from transactions import Transaction, TransactionFileReader


END = "00                    000000.00"
CREATE = f"01 {'ada':15} AM 000123.45"
REFUND = f"05 {'ada':15} {'grace':15} 000012.34"
SELL = f"03 {'Star Game':26} {'grace':15} 015.08"
BUY = f"04 {'Star Game':26} {'grace':15} {'ada':15} 015.08"


class TestTransaction:
    def test_constructs_transaction_with_unused_fields_unset(self):
        """Store the code and original line and initialize all optional fields."""
        assert vars(Transaction("03", SELL)) == {
            "code": "03", "line": SELL, "username": None, "user_type": None,
            "amount": None, "buyer": None, "seller": None, "game_name": None,
        }


class TestTransactionFileReader:
    def test_reader_dispatch_table(self, tmp_path):
        """Bind all seven codes to the correct reader and independently specified width."""
        path = tmp_path / "merged.txt"
        reader = TransactionFileReader(path)
        assert reader.path == path
        assert reader.line_readers == {
            "00": (reader._read_account_line, 31), "01": (reader._read_account_line, 31),
            "02": (reader._read_account_line, 31), "06": (reader._read_account_line, 31),
            "05": (reader._read_refund_line, 44), "03": (reader._read_sell_line, 52),
            "04": (reader._read_buy_line, 68),
        }

    @pytest.mark.parametrize("line,expected", [
        pytest.param(END, {"username": "", "user_type": "", "amount": 0}, id="00-end"),
        pytest.param(CREATE, {"username": "ada", "user_type": "AM", "amount": 12345}, id="01-create"),
        pytest.param("02" + CREATE[2:], {"username": "ada", "user_type": "AM", "amount": 12345}, id="02-delete"),
        pytest.param("06" + CREATE[2:], {"username": "ada", "user_type": "AM", "amount": 12345}, id="06-credit"),
        pytest.param(REFUND, {"buyer": "ada", "seller": "grace", "amount": 1234}, id="05-refund"),
        pytest.param(SELL, {"game_name": "Star Game", "seller": "grace", "amount": 1508}, id="03-sell"),
        pytest.param(BUY, {"game_name": "Star Game", "seller": "grace", "buyer": "ada", "amount": 1508}, id="04-buy"),
    ])
    def test_read_line_parses_each_code(self, tmp_path, line, expected):
        """Dispatch each known code and populate only the fields in its layout."""
        reader = TransactionFileReader(tmp_path / "merged.txt")
        defaults = dict.fromkeys(("username", "user_type", "amount", "buyer", "seller", "game_name"))
        transaction = reader._read_line(line, 7)
        assert vars(transaction) == {"line": line, "code": line[:2], **defaults, **expected}

    @pytest.mark.parametrize("line,message", [
        pytest.param("99 unknown", "line 7 has unknown transaction code '99'", id="unknown-code"),
        pytest.param("04 too short", "line 7 is 12 characters long, expected 68 for code 04", id="wrong-width"),
        pytest.param(BUY[:-1] + "x", r"line 7: .*not a valid money amount", id="bad-money"),
    ])
    def test_read_line_identifies_invalid_input(self, tmp_path, line, message):
        """Exercise the unknown code, wrong width and wrapped field error statements."""
        path = tmp_path / "merged.txt"
        with pytest.raises(FatalBackEndError, match=message) as caught:
            TransactionFileReader(path)._read_line(line, 7)
        assert caught.value.file_name == path

    def test_read_transactions_keeps_session_order(self, tmp_path):
        """Read multiple sessions in order and retain interior and final 00 records."""
        path = tmp_path / "merged.txt"
        path.write_bytes("\r\n".join([CREATE, END, BUY, END, END, ""]).encode())
        assert [item.code for item in TransactionFileReader(path).read_transactions()] == ["01", "00", "04", "00", "00"]

    @pytest.mark.parametrize("body", [
        pytest.param("", id="empty"),
        pytest.param(CREATE + "\n", id="missing-final-00"),
    ])
    def test_read_transactions_requires_final_marker(self, tmp_path, body):
        """Reject an empty file or a final transaction with a code other than 00."""
        path = tmp_path / "merged.txt"
        path.write_text(body, encoding="utf-8")
        with pytest.raises(FatalBackEndError, match=r"does not end with an end of session \(00\) line") as caught:
            TransactionFileReader(path).read_transactions()
        assert caught.value.file_name == path
