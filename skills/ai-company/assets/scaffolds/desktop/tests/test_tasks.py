import pytest

from __PKG__.core.tasks import Task, TaskList, ValidationError


def test_add_normalises_whitespace() -> None:
    tasks = TaskList()
    task = tasks.add("  buy   milk ")
    assert task.title == "buy milk"
    assert tasks.remaining == 1


@pytest.mark.parametrize("title", ["", "   ", "\n\t"])
def test_add_rejects_blank_titles(title: str) -> None:
    with pytest.raises(ValidationError):
        TaskList().add(title)


def test_add_rejects_overlong_title() -> None:
    with pytest.raises(ValidationError):
        TaskList().add("x" * (TaskList.MAX_TITLE + 1))


def test_set_done_and_remaining_invariant() -> None:
    tasks = TaskList()
    first = tasks.add("one")
    tasks.add("two")
    tasks.set_done(first.id, True)
    assert tasks.remaining == 1
    assert tasks.remaining == sum(not t.done for t in tasks.tasks)


def test_remove_unknown_id_raises() -> None:
    with pytest.raises(KeyError):
        TaskList().remove("missing")


def test_round_trip_dict() -> None:
    task = Task("unicode ✓ مهمة", done=True)
    assert Task.from_dict(task.to_dict()) == task
