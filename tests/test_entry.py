import subprocess
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]


def test_entry_rejects_a_missing_base_path_with_the_usage_exit_code(tmp_path: Path) -> None:
    missing = tmp_path / "missing"

    result = subprocess.run(
        [sys.executable, str(_REPO_ROOT / "vidcat.pyw"), str(missing)],
        capture_output=True,
        check=False,
        text=True,
        timeout=120,
    )

    assert result.returncode == 2
    assert result.stderr is not None and "is not a directory" in result.stderr
