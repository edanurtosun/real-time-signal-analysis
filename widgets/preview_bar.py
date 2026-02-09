"""Alt preview/thumbnail bar – grafik tiplerini sürükle-bırak kaynağı olarak sunar."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QScrollArea,
    QLabel,
    QFrame,
    QVBoxLayout,
)
from PySide6.QtCore import Qt, QMimeData
from PySide6.QtGui import QDrag, QPixmap, QPainter, QColor, QFont

from utils.constants import (
    GraphType,
    MIME_GRAPH_TYPE,
    PREVIEW_THUMB_WIDTH,
    PREVIEW_THUMB_HEIGHT,
    PREVIEW_BAR_HEIGHT,
    COLOR_I,
    COLOR_SPECTRUM,
    COLOR_SCATTER,
)


class PreviewThumbnail(QFrame):
    """Preview bar'daki tek bir grafik tipi kartı – sürükleme başlatır."""

    _COLOR_MAP: dict[GraphType, str] = {
        GraphType.WAVEFORM: COLOR_I,
        GraphType.SPECTRUM: COLOR_SPECTRUM,
        GraphType.CONSTELLATION: COLOR_SCATTER,
    }

    _ICON_MAP: dict[GraphType, str] = {
        GraphType.WAVEFORM: "〰",
        GraphType.SPECTRUM: "📊",
        GraphType.CONSTELLATION: "✦",
    }

    _DESC_MAP: dict[GraphType, str] = {
        GraphType.WAVEFORM: "I/Q Zaman Domeni",
        GraphType.SPECTRUM: "Frekans–Magnitude",
        GraphType.CONSTELLATION: "IQ Scatter",
    }

    def __init__(self, graph_type: GraphType, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._graph_type = graph_type
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Kart görünümünü oluştur."""
        self.setFixedSize(PREVIEW_THUMB_WIDTH, PREVIEW_THUMB_HEIGHT)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

        accent = self._COLOR_MAP.get(self._graph_type, "#888")

        self.setStyleSheet(f"""
            QFrame {{
                background: #1e1e2e;
                border: 2px solid {accent};
                border-radius: 8px;
            }}
            QFrame:hover {{
                background: #2a2a3d;
                border: 2px solid {accent};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(4)

        # Simge
        icon_label = QLabel(self._ICON_MAP.get(self._graph_type, "?"))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("font-size: 24px; background: transparent; border: none;")
        layout.addWidget(icon_label)

        # Başlık
        title_label = QLabel(self._graph_type.value)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet(
            f"color: {accent}; font-weight: bold; font-size: 12px; "
            "background: transparent; border: none;"
        )
        layout.addWidget(title_label)

        # Açıklama
        desc_label = QLabel(self._DESC_MAP.get(self._graph_type, ""))
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setStyleSheet(
            "color: #888; font-size: 9px; background: transparent; border: none;"
        )
        layout.addWidget(desc_label)

    # ── Drag başlatma ─────────────────────────────────────────────────────

    def mousePressEvent(self, event) -> None:
        """Sol tık ile sürükleme hazırlığı."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start_pos = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        """Sürükleme mesafesi aşılınca drag başlat."""
        if not (event.buttons() & Qt.MouseButton.LeftButton):
            return

        if hasattr(self, "_drag_start_pos"):
            distance = (event.position().toPoint() - self._drag_start_pos).manhattanLength()
            if distance < 10:
                return

        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setData(MIME_GRAPH_TYPE, self._graph_type.value.encode())
        drag.setMimeData(mime_data)

        # Drag pixmap
        pixmap = QPixmap(120, 40)
        pixmap.fill(QColor("#2a2a3d"))
        painter = QPainter(pixmap)
        painter.setPen(QColor("#e0e0e0"))
        painter.setFont(QFont("Arial", 10))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, self._graph_type.value)
        painter.end()
        drag.setPixmap(pixmap)

        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        drag.exec(Qt.DropAction.CopyAction)
        self.setCursor(Qt.CursorShape.OpenHandCursor)


class PreviewBar(QWidget):
    """Altta yatay kaydırılabilir preview/thumbnail bar.

    Her grafik tipi için bir PreviewThumbnail kartı içerir.
    Kullanıcı bu kartları workspace grid'ine sürükleyerek grafik ekler.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(PREVIEW_BAR_HEIGHT)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Yatay scroll area ve thumbnail kartları oluştur."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 4, 8, 4)
        main_layout.setSpacing(0)

        # Bölüm başlığı
        header = QLabel("⬇ Grafik eklemek için sürükleyin")
        header.setStyleSheet(
            "color: #888; font-size: 10px; padding: 2px; "
            "background: transparent; border: none;"
        )
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header)

        # Scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll_area.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollBar:horizontal { height: 6px; background: #1a1a2e; }"
            "QScrollBar::handle:horizontal { background: #555; border-radius: 3px; }"
        )

        container = QWidget()
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(12)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Her grafik tipi için thumbnail
        for graph_type in GraphType:
            thumb = PreviewThumbnail(graph_type)
            container_layout.addWidget(thumb)

        scroll_area.setWidget(container)
        main_layout.addWidget(scroll_area)

        self.setStyleSheet(
            "background: #16161e; border-top: 1px solid #333;"
        )
