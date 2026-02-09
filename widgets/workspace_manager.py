"""Workspace yöneticisi – QTabWidget ile sekmeli workspace yönetimi."""

from __future__ import annotations

from PySide6.QtWidgets import QTabWidget, QWidget, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt

from core.data_models import SignalData
from widgets.workspace import WorkspaceWidget


class WorkspaceManager(QTabWidget):
    """Sekmeli workspace yöneticisi.

    '+' butonu ile yeni workspace oluşturur.
    Her tab kendi WorkspaceWidget'ını (2x4 grid) barındırır.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._workspace_counter: int = 0
        self._setup_ui()
        # İlk workspace'i oluştur
        self.add_workspace()

    def _setup_ui(self) -> None:
        """Tab widget stilini ve '+' butonunu ayarla."""
        self.setTabsClosable(True)
        self.setMovable(True)
        self.tabCloseRequested.connect(self._close_workspace)

        # "+" butonu – son tab olarak yeni workspace oluşturur
        add_btn = QPushButton("+")
        add_btn.setFixedSize(30, 30)
        add_btn.setToolTip("Yeni Workspace Ekle")
        add_btn.clicked.connect(self.add_workspace)
        add_btn.setStyleSheet("""
            QPushButton {
                background: #7c3aed;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background: #9333ea;
            }
        """)
        ##self.setCornerWidget(add_btn, Qt.Corner.TopRightCorner)
        corner_wrapper = QWidget()
        corner_layout = QHBoxLayout(corner_wrapper)

        # SAĞDAN SOLA ÇEKEN AYAR
        corner_layout.setContentsMargins(0, 0, 12, 0)
        corner_layout.setSpacing(0)

        corner_layout.addWidget(add_btn)

        self.setCornerWidget(corner_wrapper, Qt.TopRightCorner)

        self.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background: #16161e;
            }
            QTabBar::tab {
                background: #1e1e2e;
                color: #aaa;
                padding: 8px 20px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-size: 12px;
            }
            QTabBar::tab:selected {
                background: #2a2a3d;
                color: #e0e0e0;
            }
            QTabBar::tab:hover {
                background: #333;
            }
            QTabBar::close-button {
                image: none;
                subcontrol-position: right;
            }
        """)

    def add_workspace(self) -> None:
        """Yeni workspace tab'ı oluştur ve ekle."""
        self._workspace_counter += 1
        workspace = WorkspaceWidget()
        name = f"Workspace {self._workspace_counter}"
        index = self.addTab(workspace, name)
        self.setCurrentIndex(index)

    def _close_workspace(self, index: int) -> None:
        """Workspace tab'ını kapat (en az 1 tab kalmalı)."""
        if self.count() > 1:
            widget = self.widget(index)
            self.removeTab(index)
            if widget is not None:
                widget.deleteLater()

    def update_all_workspaces(self, data: SignalData) -> None:
        """Sadece aktif workspace'deki grafikleri güncelle.

        Görünmeyen tab'ları güncellemek gereksiz CPU kullanımına yol açar.
        """
        workspace = self.currentWidget()
        if isinstance(workspace, WorkspaceWidget):
            workspace.update_all_graphs(data)

    def current_workspace(self) -> WorkspaceWidget | None:
        """Aktif workspace'i döndür."""
        widget = self.currentWidget()
        return widget if isinstance(widget, WorkspaceWidget) else None
