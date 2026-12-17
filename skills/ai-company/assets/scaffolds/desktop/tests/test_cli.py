import json
from pathlib import Path

import pytest

from __PKG__.cli import run


def call(capsys: pytest.CaptureFixture[str], data: Path, *argv: str) -> tuple[int, dict]:
    code = run([*argv, "--json", "--data", str(data)])
    return code, json.loads(capsys.readouterr().out)


def test_add_list_done_remove_round_trip(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    data = tmp_path / "tasks.json"
    code, added = call(capsys, data, "add", "Write the brief")
    assert code == 0 and added["ok"]
    task_id = added["task"]["id"]

    _, listed = call(capsys, data, "list")
    assert [t["title"] for t in listed["tasks"]] == ["Write the brief"]

    _, done = call(capsys, data, "done", task_id[:6])
    assert done["task"]["done"] is True
    _, again = call(capsys, data, "done", task_id[:6])
    assert again["task"]["done"] is True

    _, info = call(capsys, data, "info")
    assert (info["total"], info["remaining"]) == (1, 0)

    _, removed = call(capsys, data, "remove", task_id)
    assert removed["removed"] == task_id


def test_blank_title_fails_loudly(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    code, out = call(capsys, tmp_path / "t.json", "add", "   ")
    assert code == 1
    assert out["error"]["code"] == "invalid_input"


def test_unknown_id_fails_loudly(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    code, out = call(capsys, tmp_path / "t.json", "remove", "nope")
    assert code == 1
    assert out["error"]["code"] == "not_found"


def test_human_output(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    assert run(["list", "--data", str(tmp_path / "t.json")]) == 0
    assert "(no tasks)" in capsys.readouterr().out
