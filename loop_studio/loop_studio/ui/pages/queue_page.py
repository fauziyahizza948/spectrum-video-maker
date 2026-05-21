"""Batch export queue view."""

from __future__ import annotations

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...export.queue import ExportQueue, JobState


class QueuePage(QWidget):
    def __init__(self, queue: ExportQueue, parent=None) -> None:
        super().__init__(parent)
        self.queue = queue
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        title = QLabel("Export queue")
        title.setObjectName("TitleLabel")
        root.addWidget(title)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Project", "State", "Progress", "Output", "Notes"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.table)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(500)

    def _refresh(self) -> None:
        jobs = self.queue.jobs()
        self.table.setRowCount(len(jobs))
        for r, q in enumerate(jobs):
            self.table.setItem(r, 0, QTableWidgetItem(q.job.project.name))
            self.table.setItem(r, 1, QTableWidgetItem(q.state.value))
            self.table.setItem(r, 2, QTableWidgetItem(f"{q.progress * 100:.1f}%"))
            self.table.setItem(r, 3, QTableWidgetItem(str(q.job.output)))
            note = q.status if q.state != JobState.FAILED else (q.error or "")
            self.table.setItem(r, 4, QTableWidgetItem(note))
