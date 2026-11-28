"""Statement cases for the shared data file and the three record layouts."""

import pytest

from data_files import AvailableGamesFile, DataFile, GameCollectionFile, UserAccountsFile
from error_log import FatalBackEndError
from field_format import FieldFormatError


ACCOUNTS_END = f"{'END':15}    000000.00"
GAMES_END = f"{'END':26} {'':15} 000.00"
COLLECTION_END = f"{'END':26} {'':15}"
ACCOUNT = f"{'ada':15} AM 000123.45"
GAME = f"{'Star Game':26} {'ada':15} 015.08"
COLLECTION = f"{'Star Game':26} {'ada':15}"


class TestDataFile:
    def test_base_method_contracts(self, tmp_path):
        """Store the file path and exercise both unimplemented base hooks."""
        path = tmp_path / "base.txt"
        data_file = DataFile(path)
        assert data_file.path == path
        with pytest.raises(NotImplementedError):
            data_file.parse_line("unused")
        with pytest.raises(NotImplementedError):
            data_file.end_record()

    @pytest.mark.parametrize("file_type,line,end,expected", [
        pytest.param(UserAccountsFile, ACCOUNT, ACCOUNTS_END,
                     {"username": "ada", "user_type": "AM", "credit_cents": 12345}, id="accounts"),
        pytest.param(AvailableGamesFile, GAME, GAMES_END,
                     {"game_name": "Star Game", "seller": "ada", "price_cents": 1508}, id="games"),
        pytest.param(GameCollectionFile, COLLECTION, COLLECTION_END,
                     {"game_name": "Star Game", "owner": "ada"}, id="collection"),
    ])
    def test_reads_and_writes_each_layout(self, tmp_path, file_type, line, end, expected):
        """Check subclass parsing and END construction using known fixed-width bytes."""
        source = tmp_path / "old.txt"
        source.write_bytes(f"{line}\r\n{end}\r\n".encode())
        records = file_type(source).read_records()
        assert [vars(record) for record in records] == [expected]
        target = tmp_path / "new.txt"
        file_type(target).write_records(records)
        assert target.read_bytes() == f"{line}\n{end}\n".encode()

    def test_reads_empty_list_and_writes_end_only(self, tmp_path):
        """Execute the no-record case for both loops."""
        path = tmp_path / "empty-accounts.txt"
        accounts = UserAccountsFile(path)
        accounts.write_records([])
        assert path.read_bytes() == f"{ACCOUNTS_END}\n".encode()
        assert accounts.read_records() == []

    @pytest.mark.parametrize("body,message", [
        pytest.param("short\n", "line 1 is 5 characters long, expected 28", id="bad-length"),
        pytest.param(f"{ACCOUNT}\n", "file does not end with an END line", id="missing-end"),
        pytest.param(f"{ACCOUNT}\n{'ada':15} ZZ 000123.45\n", r"line 2: .*not a valid user type", id="bad-type"),
    ])
    def test_read_records_reports_malformed_input(self, tmp_path, body, message):
        """Raise a fatal error with the relevant line number and source path."""
        path = tmp_path / "accounts.txt"
        path.write_text(body, encoding="utf-8")
        with pytest.raises(FatalBackEndError, match=message) as caught:
            UserAccountsFile(path).read_records()
        assert caught.value.file_name == path

    def test_user_accounts_rejects_unknown_type(self, tmp_path):
        """Exercise the subclass's invalid-type statement before wrapper handling."""
        with pytest.raises(FieldFormatError, match="not a valid user type"):
            UserAccountsFile(tmp_path / "accounts.txt").parse_line(f"{'ada':15} ZZ 000123.45")
