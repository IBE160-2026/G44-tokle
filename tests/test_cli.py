"""The `liquidoracle` command and its serving rules (AD-23, AD-13, NFR-6)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from flask import Flask

import liquidoracle.__main__ as cli
from liquidoracle.data import synthetic
from liquidoracle.data.store import LIVE_DB, OFFLINE_DB, Store
from liquidoracle.records import ROUTE_CLOB, ROUTE_SAMPLE, PricePoint
from liquidoracle.settings import Settings


@pytest.fixture
def in_empty_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run from a folder with no .env, so a developer's own .env cannot change the test."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def fake_server(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Replace Flask.run so no server starts; record the arguments it was given."""
    calls: dict[str, Any] = {}

    def fake_run(self: Flask, **kwargs: Any) -> None:
        calls.update(kwargs)

    monkeypatch.setattr(Flask, "run", fake_run)
    monkeypatch.setattr(cli, "port_in_use", lambda host, port: False)
    return calls


def fake_repository(root: Path) -> Path:
    """A folder that looks like the repository: pyproject.toml and the committed Synthetic Wallets."""
    (root / "pyproject.toml").write_text("", encoding="utf-8")
    synthetic.write_small(root)
    return root


def test_load_sample_fills_offline_db_whatever_the_flags(
    in_empty_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-14, FR-14: load-sample regenerates the coin-flippers and loads every Sample Wallet into offline.db.

    `.env` says OFFLINE=false; load-sample still writes offline.db and never live.db. A second run
    gives the same count, one snapshot per Wallet (Edvard, 2026-11-19).
    """
    monkeypatch.setattr(synthetic, "COIN_FLIPPERS", 2)
    fake_repository(in_empty_dir)
    (in_empty_dir / ".env").write_text("OFFLINE=false\n", encoding="utf-8")
    for _ in range(2):
        assert cli.main(["load-sample"]) == 0
        assert "Done: 10 Sample Wallets" in capsys.readouterr().out  # 8 committed (Story 4.6) + 2 coin-flippers
    assert len(list((in_empty_dir / synthetic.COIN_FLIPPER_DIR).glob("*.json"))) == 2
    assert not (in_empty_dir / LIVE_DB).exists()
    db = Store(in_empty_dir / OFFLINE_DB)
    try:
        assert db.wallet_count() == 10
        assert db._connection().execute("SELECT COUNT(*) FROM snapshot").fetchone() == (10,)
    finally:
        db.close()


def test_load_sample_outside_the_repository_writes_nothing(
    in_empty_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-14: load-sample run from the wrong folder stops with a plain message and writes nothing."""
    assert cli.main(["load-sample"]) == 2
    assert "must run from the LiquidOracle repository folder" in capsys.readouterr().err
    assert not (in_empty_dir / "instance").exists()


def test_load_sample_stops_plainly_on_a_broken_wallet_file(
    in_empty_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-14: a malformed Sample Dataset file stops load-sample with its name, not a traceback."""
    monkeypatch.setattr(synthetic, "COIN_FLIPPERS", 1)
    fake_repository(in_empty_dir)
    (in_empty_dir / synthetic.SMALL_DIR / "broken.json").write_text("{", encoding="utf-8")
    assert cli.main(["load-sample"]) == 2
    assert "broken.json" in capsys.readouterr().err


def test_run_uses_the_serving_rules(in_empty_dir: Path, fake_server: dict[str, Any]) -> None:
    """AD-23, NFR-3: run binds to 127.0.0.1 on port 8044 with debug, reloader and dotenv loading off."""
    assert cli.main(["run"]) == 0
    assert fake_server == {
        "host": "127.0.0.1",
        "port": 8044,
        "debug": False,
        "use_reloader": False,
        "load_dotenv": False,
    }


def test_port_flag_beats_env_file(in_empty_dir: Path, fake_server: dict[str, Any]) -> None:
    """AD-13: `--port` wins over PORT in .env."""
    (in_empty_dir / ".env").write_text("PORT=9000\n", encoding="utf-8")
    assert cli.main(["run", "--port", "9100"]) == 0
    assert fake_server["port"] == 9100


def test_pace_above_five_stops_run_with_a_plain_message(
    in_empty_dir: Path, fake_server: dict[str, Any], capsys: pytest.CaptureFixture[str]
) -> None:
    """NFR-6: POLYMARKET_REQUESTS_PER_SECOND=6 stops the start with exit code 2, one sentence, no traceback."""
    (in_empty_dir / ".env").write_text("POLYMARKET_REQUESTS_PER_SECOND=6\n", encoding="utf-8")
    assert cli.main(["run"]) == 2
    err = capsys.readouterr().err
    assert err.startswith("LiquidOracle cannot start: POLYMARKET_REQUESTS_PER_SECOND is 6")
    assert "at most 5 requests per second" in err
    assert "Traceback" not in err
    assert fake_server == {}  # the server never started


def test_bad_env_value_stops_run_with_a_plain_message(
    in_empty_dir: Path, fake_server: dict[str, Any], capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-13: a bad value such as PORT=abc stops the start with a sentence naming the key."""
    (in_empty_dir / ".env").write_text("PORT=abc\n", encoding="utf-8")
    assert cli.main(["run"]) == 2
    err = capsys.readouterr().err
    assert "PORT must be a whole number" in err
    assert "Traceback" not in err


def test_busy_port_stops_run_with_a_plain_message(
    in_empty_dir: Path, fake_server: dict[str, Any], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-23: if the port already answers, run stops instead of starting a second, silent server."""
    monkeypatch.setattr(cli, "port_in_use", lambda host, port: True)
    assert cli.main(["run"]) == 2
    assert "port 8044 is already in use" in capsys.readouterr().err
    assert fake_server == {}


@pytest.fixture
def captured_settings(monkeypatch: pytest.MonkeyPatch) -> list[Settings]:
    """Replace serve() so no server starts; record the Settings that main() built."""
    seen: list[Settings] = []
    monkeypatch.setattr(cli, "serve", lambda settings: seen.append(settings) or 0)
    return seen


def test_offline_and_seed_flags_reach_the_settings(in_empty_dir: Path, captured_settings: list[Settings]) -> None:
    """AD-13: `run --offline --seed 7` gives settings with Offline Mode on and Seed 7."""
    assert cli.main(["run", "--offline", "--seed", "7"]) == 0
    assert (captured_settings[0].offline, captured_settings[0].seed) == (True, 7)


def test_offline_in_env_file_holds_when_no_flag_is_given(in_empty_dir: Path, captured_settings: list[Settings]) -> None:
    """AD-13: OFFLINE=true in .env turns on Offline Mode when --offline is not given."""
    (in_empty_dir / ".env").write_text("OFFLINE=true\nSEED=9\n", encoding="utf-8")
    assert cli.main(["run"]) == 0
    assert (captured_settings[0].offline, captured_settings[0].seed) == (True, 9)


def test_port_in_use_is_true_when_the_port_answers(monkeypatch: pytest.MonkeyPatch) -> None:
    """AD-23: a port that accepts a connection counts as in use (the Windows double-start bug)."""

    class Answering:
        def __enter__(self) -> "Answering":
            return self

        def __exit__(self, *exc: object) -> None:
            return None

    monkeypatch.setattr(cli.socket, "create_connection", lambda address, timeout: Answering())
    assert cli.port_in_use("127.0.0.1", 8044) is True


@pytest.mark.parametrize("error", [ConnectionRefusedError(), TimeoutError(), OSError("unreachable")])
def test_port_in_use_is_false_when_nothing_answers(monkeypatch: pytest.MonkeyPatch, error: OSError) -> None:
    """AD-23: a refused, timed-out or failed connection means the port is free."""

    def refuse(address: object, timeout: float) -> None:
        raise error

    monkeypatch.setattr(cli.socket, "create_connection", refuse)
    assert cli.port_in_use("127.0.0.1", 8044) is False


def test_load_sample_stops_plainly_on_a_broken_database(
    in_empty_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-14, AD-6: an offline.db that is not a database stops load-sample with a plain message, not a traceback."""
    monkeypatch.setattr(synthetic, "COIN_FLIPPERS", 1)
    fake_repository(in_empty_dir)
    (in_empty_dir / OFFLINE_DB).parent.mkdir(parents=True, exist_ok=True)
    (in_empty_dir / OFFLINE_DB).write_text("this is not a database " * 100, encoding="utf-8")
    assert cli.main(["load-sample"]) == 2
    assert "load-sample stopped:" in capsys.readouterr().err


def test_run_offline_serves_the_sample_pages(in_empty_dir: Path, fake_server: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    """AD-13, FR-14 (Story 1.7): `run --offline` from the repository folder hands the pages the
    OfflineClient and offline.db, so a loaded Sample Wallet's Verdict page is served."""
    monkeypatch.setattr(synthetic, "COIN_FLIPPERS", 1)
    fake_repository(in_empty_dir)
    assert cli.main(["load-sample"]) == 0
    apps: list[Flask] = []
    monkeypatch.setattr(Flask, "run", lambda self, **kwargs: apps.append(self))
    assert cli.main(["run", "--offline"]) == 0
    page = apps[0].test_client().get(f"/wallet/{synthetic.address_of('sharp-trader')}").get_data(as_text=True)
    assert "Skilled (high confidence)" in page
    assert not (in_empty_dir / LIVE_DB).exists()


def test_run_offline_outside_the_repository_stops(
    in_empty_dir: Path, fake_server: dict[str, Any], capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-14: Offline Mode needs the Sample Dataset, so `run --offline` elsewhere stops with a plain message."""
    assert cli.main(["run", "--offline"]) == 2
    assert "must run from the LiquidOracle repository folder" in capsys.readouterr().err
    assert fake_server == {}


def test_run_with_a_broken_database_stops_plainly(
    in_empty_dir: Path, fake_server: dict[str, Any], capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-6: an offline.db that is not a database stops the start with a sentence, not a traceback."""
    fake_repository(in_empty_dir)
    (in_empty_dir / OFFLINE_DB).parent.mkdir(parents=True, exist_ok=True)
    (in_empty_dir / OFFLINE_DB).write_text("this is not a database " * 100, encoding="utf-8")
    assert cli.main(["run", "--offline"]) == 2
    err = capsys.readouterr().err
    assert "cannot be opened" in err and "Delete that file" in err and "Traceback" not in err
    assert fake_server == {}


def test_load_sample_forgets_the_sample_datasets_stored_price_windows(
    in_empty_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AD-14 (Story 6.5, matrix "Old `offline.db`"): an offline database that ran a Copy Test before the Sample
    Dataset had a token's prices holds an empty window for it, which is never asked again. load-sample drops the
    windows read from the Sample Dataset and says so; a window from Polymarket's route is kept."""
    monkeypatch.setattr(synthetic, "COIN_FLIPPERS", 2)
    fake_repository(in_empty_dir)
    db = Store(in_empty_dir / OFFLINE_DB)
    try:
        db.save_prices("7001", ((100, 200),), (), ROUTE_SAMPLE)
        db.save_prices("7001", ((300, 400),), (PricePoint("7001", 350, 0.5),), ROUTE_SAMPLE)
        db.save_prices("7002", ((100, 200),), (PricePoint("7002", 150, 0.4),), ROUTE_CLOB)
    finally:
        db.close()
    assert cli.main(["load-sample"]) == 0
    assert "Forgot 2 stored price windows of the Sample Dataset" in capsys.readouterr().out
    db = Store(in_empty_dir / OFFLINE_DB)
    try:
        assert db.price_windows("7001") == () and db.prices("7001") == ()
        assert db.price_windows("7002") == ((100, 200),) and len(db.prices("7002")) == 1
    finally:
        db.close()
    assert cli.main(["load-sample"]) == 0
    assert "Forgot" not in capsys.readouterr().out
