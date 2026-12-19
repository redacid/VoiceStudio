import os
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_make_dev_exposes_configured_bun_to_nested_commands(tmp_path):
    bun_dir = tmp_path / "custom-bun"
    bun_dir.mkdir()
    bun = bun_dir / "bun"
    bun.write_text('#!/bin/sh\nif [ "$1" = run ]; then exec bun nested; fi\necho nested-bun-ok\n')
    bun.chmod(0o755)

    result = subprocess.run(
        ["make", "dev", f"BUN_BIN={bun}"],
        cwd=ROOT,
        env={**os.environ, "PATH": "/usr/bin:/bin"},
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert "nested-bun-ok" in result.stdout


def test_make_dev_finds_bun_in_home_when_not_on_path(tmp_path):
    bun_dir = tmp_path / ".bun" / "bin"
    bun_dir.mkdir(parents=True)
    bun = bun_dir / "bun"
    bun.write_text('#!/bin/sh\nif [ "$1" = run ]; then exec bun nested; fi\necho nested-bun-ok\n')
    bun.chmod(0o755)

    result = subprocess.run(
        ["make", "dev"],
        cwd=ROOT,
        env={**os.environ, "HOME": str(tmp_path), "PATH": "/usr/bin:/bin"},
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    assert "nested-bun-ok" in result.stdout