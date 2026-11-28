"""Statement coverage for the transaction processor and full paths through buy."""

from io import StringIO

import pytest

from error_log import ErrorLog
from records import GameForSale, OwnedGame, UserAccount
from transaction_processor import TransactionProcessor
from transactions import Transaction


def transaction(code, **fields):
    item = Transaction(code, f"{code} fixture")
    for name, value in fields.items():
        setattr(item, name, value)
    return item


@pytest.fixture
def account_state():
    output = StringIO()
    processor = TransactionProcessor(
        [UserAccount("buyer", "BS", 1000), UserAccount("seller", "SS", 2000)],
        [GameForSale("Nova", "seller", 1000), GameForSale("Comet", "buyer", 300)],
        [OwnedGame("Old Game", "seller"), OwnedGame("First Game", "buyer")],
        ErrorLog(output),
    )
    return processor, output


def balances(processor):
    return {account.username: account.credit_cents for account in processor.user_accounts()}


class TestTransactionProcessor:
    def test_initial_state_and_handler_map(self, account_state):
        """Retain input order, initialize inventory, and bind each transaction handler."""
        processor, output = account_state
        assert list(balances(processor).items()) == [("buyer", 1000), ("seller", 2000)]
        assert [game.game_name for game in processor.games_for_sale] == ["Nova", "Comet"]
        assert [game.game_name for game in processor.owned_games] == ["Old Game", "First Game"]
        assert processor.error_log.output is output
        assert processor.handlers == {
            "00": processor._end_session, "01": processor._create_user, "02": processor._delete_user,
            "03": processor._sell_game, "04": processor._buy_game, "05": processor._refund,
            "06": processor._add_credit,
        }

    def test_apply_all_preserves_order_and_continues_after_rejection(self, account_state):
        """Apply a stream in order and continue after a duplicate create is skipped."""
        processor, output = account_state
        processor.apply_all([
            transaction("01", username="new", user_type="AM", amount=0),
            transaction("01", username="new", user_type="AA", amount=999),
            transaction("06", username="new", amount=150),
            transaction("00"),
        ])
        assert balances(processor) == {"buyer": 1000, "seller": 2000, "new": 150}
        assert processor.users["new"].user_type == "AM"
        assert output.getvalue().count("ERROR:") == 1
        assert "unique user name" in output.getvalue()

    def test_end_session_keeps_state(self, account_state):
        """Exercise the no-op handler and verify all three data sets remain unchanged."""
        processor, output = account_state
        accounts_before, listings_before, collection_before = (
            balances(processor), list(processor.games_for_sale), list(processor.owned_games),
        )
        assert processor._end_session(transaction("00")) is None
        assert (balances(processor), processor.games_for_sale, processor.owned_games) == (
            accounts_before, listings_before, collection_before,
        )
        assert output.getvalue() == ""

    def test_create_user(self, account_state):
        """Add a unique account, then reject one with an existing name."""
        processor, output = account_state
        processor._create_user(transaction("01", username="new", user_type="AM", amount=500))
        processor._create_user(transaction("01", username="new", user_type="AA", amount=999))
        assert vars(processor.users["new"]) == {"username": "new", "user_type": "AM", "credit_cents": 500}
        assert "user 'new' already exists" in output.getvalue()

    def test_delete_user_and_related_records(self, account_state):
        """Remove the account, its listings and collection, retaining other records."""
        processor, output = account_state
        processor._delete_user(transaction("02", username="seller"))
        assert balances(processor) == {"buyer": 1000}
        assert [game.seller for game in processor.games_for_sale] == ["buyer"]
        assert [game.owner for game in processor.owned_games] == ["buyer"]
        assert output.getvalue() == ""

    def test_sell_game(self, account_state):
        """Append the listing with the supplied seller and price."""
        processor, output = account_state
        processor._sell_game(transaction("03", seller="seller", game_name="New Game", amount=550))
        assert len(processor.games_for_sale) == 3
        assert vars(processor.games_for_sale[-1]) == {"game_name": "New Game", "seller": "seller", "price_cents": 550}
        assert output.getvalue() == ""

    def test_refund_transfers_credit_back_to_buyer(self, account_state):
        """Debit the seller and credit the buyer without changing the collection."""
        processor, output = account_state
        collection = list(processor.owned_games)
        processor._refund(transaction("05", buyer="buyer", seller="seller", amount=123))
        assert balances(processor) == {"buyer": 1123, "seller": 1877}
        assert processor.owned_games == collection
        assert output.getvalue() == ""

    def test_add_credit_uses_delta(self, account_state):
        """Increment credit by the transaction amount, keeping other balances intact."""
        processor, output = account_state
        processor._add_credit(transaction("06", username="buyer", amount=250))
        assert balances(processor) == {"buyer": 1250, "seller": 2000}
        assert output.getvalue() == ""

    @pytest.mark.parametrize("handler,code,fields", [
        pytest.param("_delete_user", "02", {"username": "absent"}, id="delete"),
        pytest.param("_sell_game", "03", {"seller": "absent", "game_name": "New", "amount": 500}, id="sell"),
        pytest.param("_refund", "05", {"buyer": "buyer", "seller": "absent", "amount": 500}, id="refund"),
        pytest.param("_add_credit", "06", {"username": "absent", "amount": 500}, id="add-credit"),
    ])
    def test_missing_user_leaves_state_unchanged(self, account_state, handler, code, fields):
        """Execute the early returns for delete, sell, refund and add-credit."""
        processor, output = account_state
        listings, collection = list(processor.games_for_sale), list(processor.owned_games)
        getattr(processor, handler)(transaction(code, **fields))
        assert balances(processor) == {"buyer": 1000, "seller": 2000}
        assert (processor.games_for_sale, processor.owned_games) == (listings, collection)
        assert output.getvalue().count("ERROR:") == 1
        assert "user 'absent' does not exist" in output.getvalue()

    def test_user_exists_reports_false_only_for_missing_account(self, account_state):
        """Check both results of the shared account check and its diagnostic."""
        processor, output = account_state
        item = transaction("05")
        assert processor._user_exists("buyer", item) is True
        assert output.getvalue() == ""
        assert processor._user_exists("absent", item) is False
        assert "user 'absent' does not exist" in output.getvalue()

    @pytest.mark.parametrize("amount,allowed,expected", [
        pytest.param(1000, True, {"buyer": 0, "seller": 3000}, id="exact-balance"),
        pytest.param(1001, False, {"buyer": 1000, "seller": 2000}, id="one-cent-short"),
    ])
    def test_transfer_credit(self, account_state, amount, allowed, expected):
        """Check the zero-balance boundary and atomic rejection one cent above it."""
        processor, output = account_state
        assert processor._transfer_credit("buyer", "seller", amount, transaction("04")) is allowed
        assert balances(processor) == expected
        assert ("negative balance" in output.getvalue()) is (not allowed)


class TestBuyGamePaths:
    @pytest.mark.parametrize("buyer,seller,amount,checks,transfers,error", [
        pytest.param("absent-buyer", "absent-seller", 1000, ("absent-buyer",), (),
                     "user 'absent-buyer' does not exist", id="P1-buyer-absent"),
        pytest.param("buyer", "absent-seller", 1000, ("buyer", "absent-seller"), (),
                     "user 'absent-seller' does not exist", id="P2-seller-absent"),
        pytest.param("buyer", "seller", 1001, ("buyer", "seller"), (1001,),
                     "negative balance", id="P3-transfer-rejected"),
        pytest.param("buyer", "seller", 1000, ("buyer", "seller"), (1000,),
                     None, id="P4-purchase-accepted"),
    ])
    def test_buy_game_path(self, account_state, monkeypatch, buyer, seller, amount, checks, transfers, error):
        """Observe short-circuit decisions, transfer attempts, balances and ownership."""
        processor, output = account_state
        item = transaction("04", buyer=buyer, seller=seller, amount=amount, game_name="Nova")
        prior = list(processor.owned_games)
        checked, attempted = [], []
        user_exists, transfer_credit = processor._user_exists, processor._transfer_credit

        def record_check(username, entry):
            checked.append(username)
            return user_exists(username, entry)

        def record_transfer(payer, payee, cents, entry):
            assert (payer, payee) == (buyer, seller)
            attempted.append(cents)
            return transfer_credit(payer, payee, cents, entry)

        monkeypatch.setattr(processor, "_user_exists", record_check)
        monkeypatch.setattr(processor, "_transfer_credit", record_transfer)
        processor._buy_game(item)

        assert tuple(checked) == checks
        assert tuple(attempted) == transfers
        if error is None:
            assert output.getvalue() == ""
            assert balances(processor) == {"buyer": 0, "seller": 3000}
            assert processor.owned_games[:-1] == prior
            assert vars(processor.owned_games[-1]) == {"game_name": "Nova", "owner": "buyer"}
        else:
            assert output.getvalue().count("ERROR:") == 1
            assert error in output.getvalue()
            assert balances(processor) == {"buyer": 1000, "seller": 2000}
            assert processor.owned_games == prior
