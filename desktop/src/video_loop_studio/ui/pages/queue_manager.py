"""Render queue page: list jobs, progress bars, cancel button."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...core.queue import JobStatus, QueueJob, QueueManager
from ..widgets.card import Card

COLUMNS = ["Job", "Status", "Progress", "Message"]


class QueueManagerPage(QWidget):
    def __init__(self, queue: QueueManager, parent=None) -> None:
        super().__init__(parent)
        self.queue = queue

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        header = Card("Render queue")
        header_layout = QHBoxLayout()
        title = QLabel("Background jobs")
        title.setObjectName("H2")
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        self.cancel_btn = QPushButton("Cancel selected")
        self.cancel_btn.setObjectName("Danger")
        self.cancel_btn.clicked.connect(self._cancel_selected)
        header_layout.addWidget(self.cancel_btn)
        header.add_layout(header_layout)
        layout.addWidget(header)

        self.tree = QTreeWidget()
        self.tree.setColumnCount(len(COLUMNS))
        self.tree.setHeaderLabels(COLUMNS)
        self.tree.setRootIsDecorated(False)
        self.tree.setUniformRowHeights(True)
        self.tree.setAlternatingRowColors(False)
        layout.addWidget(self.tree, 1)

        self.queue.add_listener(self._on_update)
        # Periodic refresh so the table also picks up listener-less mutations.
        timer = QTimer(self)
        timer.timeout.connect(self._refresh)
        timer.start(700)

    # ----- listener --------------------------------------------------------
    def _on_update(self, job: QueueJob) -> None:
        # Listeners may fire from worker threads; defer to next refresh tick.
        pass

    # ----- refresh --------------------------------------------------------
    def _refresh(self) -> None:
        self.tree.clear()
        for job in self.queue.jobs():
            item = QTreeWidgetItem([
                job.name,
                job.status.value,
                f"{job.progress * 100:.1f}%",
                job.message or job.error or "",
            ])
            item.setData(0, Qt.ItemDataRole.UserRole, job.job_id)
            if job.status == JobStatus.FAILED:
                item.setForeground(1, Qt.GlobalColor.red)
            elif job.status == JobStatus.DONE:
                item.setForeground(1, Qt.GlobalColor.green)
            self.tree.addTopLevelItem(item)

    # ----- actions ---------------------------------------------------------
    def _cancel_selected(self) -> None:
        for item in self.tree.selectedItems():
            job_id = item.data(0, Qt.ItemDataRole.UserRole)
            if isinstance(job_id, str):
                self.queue.cancel(job_id)
