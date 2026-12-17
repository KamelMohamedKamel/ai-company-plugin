from pathlib import Path

from __PKG__.core.tasks import TaskList
from __PKG__.services.storage import JsonTaskStore


def test_missing_file_loads_empty(tmp_path: Path) -> None:
    assert JsonTaskStore(tmp_path / "tasks.json").load().tasks == ()


def test_save_then_load(tmp_path: Path) -> None:
    store = JsonTaskStore(tmp_path / "nested" / "tasks.json")
    tasks = TaskList()
    tasks.add("persist me")
    store.save(tasks)
    assert [t.title for t in store.load().tasks] == ["persist me"]


def test_corrupt_file_is_backed_up(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_text("{not json", encoding="utf-8")
    assert JsonTaskStore(path).load().tasks == ()
    assert (tmp_path / "tasks.corrupt.json").exists()
