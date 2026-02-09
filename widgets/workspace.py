"""Tekil workspace widget'ı – 2x4 grid ile grafik hücreleri barındırır."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtWidgets import (
    QWidget,
    QGridLayout,
    QLabel,
    QFrame,
    QVBoxLayout,
    QSizePolicy,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QColor, QPen, QBrush

from core.data_models import SignalData
from utils.constants import (
    GraphType,
    GRID_ROWS,
    GRID_COLS,
    MIME_GRAPH_TYPE,
    COLOR_CELL_EMPTY,
    COLOR_CELL_HOVER,
)
from widgets.graphs.base_graph import BaseGraph
from widgets.graphs.waveform_graph import WaveformGraph
from widgets.graphs.spectrum_graph import SpectrumGraph
from widgets.graphs.constellation_graph import ConstellationGraph

if TYPE_CHECKING:
    from PySide6.QtGui import QDragEnterEvent, QDropEvent, QDragLeaveEvent, QPaintEvent


# ── Grafik tipi → Widget sınıfı eşlemesi ─────────────────────────────────────
_GRAPH_FACTORY: dict[str, type[BaseGraph]] = {
    GraphType.WAVEFORM.value: WaveformGraph,
    GraphType.SPECTRUM.value: SpectrumGraph,
    GraphType.CONSTELLATION.value: ConstellationGraph,
}


class GridCell(QFrame):
    """Grid'deki tek bir hücre – drop hedefi ve grafik konteyneri.

    Boşken placeholder gösterir, grafik bırakıldığında widget'ı barındırır.
    Arka plan ve kenar çizimi paintEvent ile yapılır (stylesheet sorunlarını önler).
    """

    def __init__(self, row: int, col: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.row = row
        self.col = col
        self._graph: BaseGraph | None = None

        # Görsel durum
        self._bg_color = QColor(COLOR_CELL_EMPTY)
        self._border_color = QColor("#444")
        self._border_dashed = True
        self._hover = False

        self.setAcceptDrops(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(150, 100)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)
        self._layout.setSpacing(0)

        self._placeholder = QLabel("+")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet(
            "color: #555; font-size: 28px; font-weight: bold; "
            "background: transparent; border: none;"
        )
        self._layout.addWidget(self._placeholder)

    @property
    def graph(self) -> BaseGraph | None:
        """Hücredeki mevcut grafik widget'ını döndür."""
        return self._graph

    def has_graph(self) -> bool:
        """Hücrede grafik var mı?"""
        return self._graph is not None

    def set_graph(self, graph: BaseGraph) -> None:
        """Hücreye grafik widget'ı yerleştir."""
        if self._graph is not None:
            self.remove_graph()

        self._placeholder.hide()
        self._graph = graph
        self._graph.remove_requested.connect(self._on_remove_requested)
        self._layout.addWidget(self._graph)
        self._graph.show()

        # Dolu hücre stili – saydam, kenarlık yok
        self._bg_color = QColor("transparent")
        self._border_dashed = False
        self.update()

    def remove_graph(self) -> None:
        """Hücredeki grafiği kaldır."""
        if self._graph is not None:
            self._graph.remove_requested.disconnect(self._on_remove_requested)
            self._layout.removeWidget(self._graph)
            self._graph.deleteLater()
            self._graph = None
            self._placeholder.show()

            # Boş hücre stiline dön
            self._bg_color = QColor(COLOR_CELL_EMPTY)
            self._border_color = QColor("#444")
            self._border_dashed = True
            self.update()

    def _on_remove_requested(self, _graph: BaseGraph) -> None:
        """Grafik kaldırma isteğini işle."""
        self.remove_graph()

    # ── Çizim ─────────────────────────────────────────────────────────────

    def paintEvent(self, event: QPaintEvent) -> None:
        """Arka plan ve kenar çizimi."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        # Arka plan
        painter.setBrush(QBrush(self._bg_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(rect, 6, 6)

        # Kenar çizgisi (sadece boş hücrelerde veya hover'da)
        if self._border_dashed or self._hover:
            pen = QPen(self._border_color, 2)
            if self._border_dashed and not self._hover:
                pen.setStyle(Qt.PenStyle.DashLine)
            else:
                pen.setStyle(Qt.PenStyle.SolidLine)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect, 6, 6)

        painter.end()

    # ── Drag & Drop olayları ──────────────────────────────────────────────

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        """Uygun MIME tipini kabul et."""
        if event.mimeData().hasFormat(MIME_GRAPH_TYPE):
            event.acceptProposedAction()
            if not self.has_graph():
                self._hover = True
                self._bg_color = QColor(COLOR_CELL_HOVER)
                self._border_color = QColor("#7c3aed")
                self.update()
        else:
            event.ignore()

    def dragLeaveEvent(self, event: QDragLeaveEvent) -> None:
        """Drag ayrılınca orijinal stile dön."""
        self._hover = False
        if not self.has_graph():
            self._bg_color = QColor(COLOR_CELL_EMPTY)
            self._border_color = QColor("#444")
        else:
            self._bg_color = QColor("transparent")
        self.update()
        event.accept()

    def dropEvent(self, event: QDropEvent) -> None:
        """Bırakılan grafik tipine göre widget oluştur."""
        self._hover = False
        mime = event.mimeData()
        if not mime.hasFormat(MIME_GRAPH_TYPE):
            event.ignore()
            return

        graph_type_str = bytes(mime.data(MIME_GRAPH_TYPE)).decode()
        graph_class = _GRAPH_FACTORY.get(graph_type_str)

        if graph_class is None:
            event.ignore()
            return

        graph = graph_class()
        self.set_graph(graph)
        event.acceptProposedAction()


class WorkspaceWidget(QWidget):
    """Tekil workspace – 2x4 grid layout ile grafik hücreleri barındırır.

    Her workspace bağımsız bir grid'e sahiptir ve
    birden fazla workspace tab olarak yönetilebilir.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._cells: list[list[GridCell]] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        """2x4 grid layout'u oluştur."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        grid_layout = QGridLayout()
        grid_layout.setSpacing(4)

        for row in range(GRID_ROWS):
            row_cells: list[GridCell] = []
            for col in range(GRID_COLS):
                cell = GridCell(row, col)
                grid_layout.addWidget(cell, row, col)
                row_cells.append(cell)
            self._cells.append(row_cells)

        layout.addLayout(grid_layout)

    def update_all_graphs(self, data: SignalData) -> None:
        """Tüm aktif grafikleri yeni veri ile güncelle."""
        for row in self._cells:
            for cell in row:
                if cell.graph is not None:
                    cell.graph.update_data(data)

    def get_active_graphs(self) -> list[BaseGraph]:
        """Tüm aktif grafiklerin listesini döndür."""
        graphs: list[BaseGraph] = []
        for row in self._cells:
            for cell in row:
                if cell.graph is not None:
                    graphs.append(cell.graph)
        return graphs
