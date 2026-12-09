from pathlib import Path

from typer.testing import CliRunner

from simulator.cli import app

runner = CliRunner()


def test_cli_runs_and_creates_output_dir(tmp_path: Path) -> None:
    out_dir = tmp_path / "raw_drops"
    result = runner.invoke(app, ["--days", "5", "--seed", "42", "--output", str(out_dir)])
    assert result.exit_code == 0
    assert out_dir.exists()


def test_cli_rejects_invalid_days() -> None:
    result = runner.invoke(app, ["--days", "0"])
    assert result.exit_code != 0
