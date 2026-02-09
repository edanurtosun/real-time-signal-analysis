"""Tüm grafik widget'ları için temel sınıf."""

from __future__ import annotations

from abc import abstractmethod

import pyqtgraph as pg
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QMenu
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction

from core.data_models import SignalData
from utils.constants import GraphType


class BaseGraph(QWidget):
    """Grafik widget'ları için soyut temel sınıf.

    Alt sınıflar `update_data` ve `graph_type` metodlarını uygulamalıdır.

    Signals:
        remove_requested: Grafik kaldırılmak istendiğinde yayınlanır.
    """

    remove_requested = Signal(object)  # self referansı gönderir

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_ui()
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

    def _setup_ui(self) -> None:
        """Temel layout'u oluştur."""
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(2, 2, 2, 2)
        self._layout.setSpacing(0)

        # Başlık etiketi
        self._title_label = QLabel(self.graph_type().value)
        self._title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title_label.setStyleSheet(
            "QLabel { color: #e0e0e0; font-size: 11px; font-weight: bold; "
            "padding: 2px; background: rgba(0,0,0,0.3); border-radius: 3px; }"
        )
        self._layout.addWidget(self._title_label)

        # pyqtgraph PlotWidget
        self._plot_widget = pg.PlotWidget()
        self._plot_widget.setBackground("#1a1a2e")
        self._plot_widget.showGrid(x=True, y=True, alpha=0.15)
        self._plot_widget.getPlotItem().hideButtons()
        self._layout.addWidget(self._plot_widget)

        # Doğrudan property-level stylesheet (selector yok, macOS uyumlu)
        self.setStyleSheet(
            "background: #1a1a2e; border: 1px solid #333; border-radius: 4px;"
        )

    def _show_context_menu(self, pos) -> None:
        """Sağ tık menüsü – grafik kaldırma seçeneği."""
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu { background: #2a2a3d; color: #e0e0e0; border: 1px solid #444; }"
            "QMenu::item:selected { background: #7c3aed; }"
        )
        remove_action = QAction("Grafiği Kaldır", self)
        remove_action.triggered.connect(lambda: self.remove_requested.emit(self))
        menu.addAction(remove_action)
        menu.exec(self.mapToGlobal(pos))

    @abstractmethod
    def graph_type(self) -> GraphType:
        """Bu widget'ın grafik tipini döndür."""
        ...

    @abstractmethod
    def update_data(self, data: SignalData) -> None:
        """Yeni veri ile grafiği güncelle."""
        ...
