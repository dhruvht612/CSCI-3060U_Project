"""Exercise the Back End entry points with the real fixed-width files."""

import io
import runpy
import sys
from pathlib import Path

import pytest

import backend
from error_log import ErrorLog, FatalBackEndError


ACCOUNTS_END = f"{'END':15}    000000.00"
GAMES_END = f"{'END':26} {'':15} 000.00"
COLLECTION_END = f"{'END':26} {'':15}"
SESSION_END = "00                    000000.00"


@pytest.fixture
def job(tmp_path):
    """One purchase where the buyer has precisely enough credit."""
    paths = [tmp_path / name for name in (
        "old-accounts", "old-games", "old-collection", "merged",
        "new-accounts", "new-games", "new-collection",
    )]
    inputs = (
        f"{'buyer':15} BS 000015.08\n{'seller':15} SS 000000.00\n{ACCOUNTS_END}\n",
        f"{'Star Game':26} {'seller':15} 015.08\n{GAMES_END}\n",
        f"{COLLECTION_END}\n",
        f"04 {'Star Game':26} {'seller':15} {'buyer':15} 015.08\n{SESSION_END}\n{SESSION_END}\n",
    )
    for path, data in zip(paths, inputs):
        path.write_text(data, encoding="utf-8")
    return paths


class TestBackend:
    def test_run_backend_reads_applies_and_writes_three_files(self, job):
        """Apply a purchase and compare all output bytes, preserving all input bytes."""
        old_bytes = [path.read_bytes() for path in job[:4]]
        stream = io.StringIO()
        backend.run_backend(*job, error_log=ErrorLog(stream))
        expected = (
            f"{'buyer':15} BS 000000.00\n{'seller':15} SS 000015.08\n{ACCOUNTS_END}\n",
            f"{'Star Game':26} {'seller':15} 015.08\n{GAMES_END}\n",
            f"{'Star Game':26} {'buyer':15}\n{COLLECTION_END}\n",
        )
        assert [path.read_bytes() for path in job[4:]] == [item.encode() for item in expected]
        assert [path.read_bytes() for path in job[:4]] == old_bytes
        assert stream.getvalue() == ""

    def test_run_backend_preserves_existing_outputs_on_invalid_input(self, job):
        """Reject the last input before opening any of the three output files."""
        job[3].write_text("99 unknown\n", encoding="utf-8")
        for path in job[4:]:
            path.write_bytes(b"previous output")
        with pytest.raises(FatalBackEndError, match="unknown transaction code"):
            backend.run_backend(*job, error_log=ErrorLog(io.StringIO()))
        assert all(path.read_bytes() == b"previous output" for path in job[4:])

    def test_main_wrong_argument_count(self, capfd):
        """Return 1 and show usage before opening files when arguments are missing."""
        assert backend.main([]) == 1
        assert capfd.readouterr().out == backend.USAGE + "\n"

    def test_main_returns_success(self, job, capfd):
        """Return 0 with no diagnostics after writing all outputs."""
        assert backend.main(job) == 0
        assert all(path.is_file() for path in job[4:])
        assert capfd.readouterr() == ("", "")

    @pytest.mark.parametrize("bad_input,diagnostic", [
        pytest.param("wrong-width", "characters long", id="fatal-format"),
        pytest.param("missing", "No such file", id="fatal-os-error"),
        pytest.param("superscript", "not a valid money amount", id="fatal-unicode-money"),
    ])
    def test_main_returns_1_and_logs_fatal_input(self, job, capfd, bad_input, diagnostic):
        """Route parsing and I/O errors to one fatal diagnostic and write no outputs."""
        if bad_input == "missing":
            job[0].unlink()
        elif bad_input == "superscript":
            job[0].write_text(f"{'buyer':15} BS 00001².08\n{ACCOUNTS_END}\n", encoding="utf-8")
        else:
            job[0].write_text("invalid\n", encoding="utf-8")
        assert backend.main(job) == 1
        output, errors = capfd.readouterr()
        assert output.startswith("ERROR: Fatal error:")
        assert diagnostic in output
        assert f"File: {job[0]}" in output
        assert errors == ""
        assert not any(path.exists() for path in job[4:])

    def test_script_entry_point_passes_exit_status_to_sys_exit(self, monkeypatch, job):
        """Execute the __main__ guard with all seven arguments and check the exit status."""
        entry = Path(backend.__file__).resolve()
        monkeypatch.setattr(sys, "argv", [str(entry), *(str(path) for path in job)])
        with pytest.raises(SystemExit) as caught:
            runpy.run_path(str(entry), run_name="__main__")
        assert caught.value.code == 0
        assert all(path.is_file() for path in job[4:])
