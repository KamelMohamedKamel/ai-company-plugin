from PySide6.QtCore import QThreadPool
from pytestqt.qtbot import QtBot

from __PKG__.ui.workers import Worker


def test_worker_returns_result(qtbot: QtBot) -> None:
    worker = Worker(sum, [1, 2, 3])
    with qtbot.waitSignal(worker.signals.finished, timeout=3000) as blocker:
        QThreadPool.globalInstance().start(worker)
    assert blocker.args == [6]


def test_worker_reports_failure(qtbot: QtBot) -> None:
    def boom() -> None:
        raise RuntimeError("disk on fire")

    worker = Worker(boom)
    with qtbot.waitSignal(worker.signals.failed, timeout=3000) as blocker:
        QThreadPool.globalInstance().start(worker)
    assert blocker.args == ["disk on fire"]
