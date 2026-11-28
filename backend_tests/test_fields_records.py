"""Fixed-width fields, record construction and error formatting."""

import io
from contextlib import redirect_stdout

import pytest

from error_log import ErrorLog, FatalBackEndError
from field_format import FieldFormat, FieldFormatError
from records import GameForSale, OwnedGame, UserAccount


class TestFieldFormat:
    @pytest.mark.parametrize("text,width,expected", [
        pytest.param("Ada", 5, "Ada  ", id="pads"),
        pytest.param("Ada Lovelace", 5, "Ada L", id="truncates"),
    ])
    def test_pad_text(self, text, width, expected):
        """Pad short text and truncate long text to the exact width."""
        assert FieldFormat.pad_text(text, width) == expected

    def test_read_text(self):
        """Read at a nonzero offset, retaining leading and internal spaces."""
        assert FieldFormat.read_text("# Ada B  tail", 1, 8) == " Ada B"

    @pytest.mark.parametrize("cents,width,expected", [
        pytest.param(1508, 6, "015.08", id="padded-price"),
        pytest.param(0, 9, "000000.00", id="zero-credit"),
    ])
    def test_format_money(self, cents, width, expected):
        """Convert integer cents to a zero-filled dollars-and-cents field."""
        assert FieldFormat.format_money(cents, width) == expected

    def test_read_money(self):
        """Convert an isolated numeric field at a nonzero offset to cents."""
        assert FieldFormat.read_money("xx015.08yy", 2, 6) == 1508

    @pytest.mark.parametrize("field", [
        pytest.param("015008", id="no-point"),
        pytest.param("01x.08", id="bad-dollars"),
        pytest.param("015.0x", id="bad-cents"),
        pytest.param("0015.8", id="one-cent-digit"),
        pytest.param("01².08", id="superscript-digit"),
        pytest.param("٠١٥.٠٨", id="non-ascii-decimal"),
    ])
    def test_read_money_rejects_invalid_fields(self, field):
        """Reject malformed fields with the parser's documented exception."""
        with pytest.raises(FieldFormatError, match="not a valid money amount"):
            FieldFormat.read_money(field, 0, 6)


class TestRecords:
    def test_user_account(self):
        """Construct an Account Manager and verify its complete 28-column line."""
        account = UserAccount("ada", "AM", 12345)
        assert vars(account) == {"username": "ada", "user_type": "AM", "credit_cents": 12345}
        assert account.to_line() == "ada             AM 000123.45"

    def test_game_for_sale(self):
        """Construct a listing and verify the name, seller and price columns."""
        game = GameForSale("A Space Game", "ada", 1508)
        assert vars(game) == {"game_name": "A Space Game", "seller": "ada", "price_cents": 1508}
        assert game.to_line() == f"{'A Space Game':26} {'ada':15} 015.08"

    def test_owned_game(self):
        """Construct an owned game and retain trailing padding on its owner."""
        game = OwnedGame("A Space Game", "ada")
        assert vars(game) == {"game_name": "A Space Game", "owner": "ada"}
        assert game.to_line() == f"{'A Space Game':26} {'ada':15}"


class TestErrorLog:
    def test_fatal_error_construction_and_log(self):
        """Keep the description and filename and format the fatal diagnostic."""
        stream = io.StringIO()
        error = FatalBackEndError("bad record", "users.txt")
        assert str(error) == error.description == "bad record"
        assert error.file_name == "users.txt"
        ErrorLog(stream).fatal(error)
        assert stream.getvalue() == "ERROR: Fatal error: bad record. File: users.txt\n"

    def test_constraint_failure(self):
        """Include the constraint, reason and original transaction in the log."""
        stream = io.StringIO()
        logger = ErrorLog(stream)
        assert logger.output is stream
        logger.constraint_failure("duplicate", "ada already exists", "01 ada")
        assert stream.getvalue() == (
            "ERROR: Failed constraint (duplicate): ada already exists. Transaction: '01 ada'\n"
        )

    def test_default_stream_follows_runtime_stdout(self):
        """A logger created under redirected stdout must write to that stream."""
        stream = io.StringIO()
        with redirect_stdout(stream):
            ErrorLog().fatal(FatalBackEndError("bad record", "users.txt"))
        assert stream.getvalue() == "ERROR: Fatal error: bad record. File: users.txt\n"
