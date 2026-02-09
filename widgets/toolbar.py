"""Üst toolbar – Start/Stop, frekans, gürültü ve FPS ayarları."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QToolBar,
    QWidget,
    QPushButton,
    QLabel,
    QDoubleSpinBox,
    QSpinBox,
    QHBoxLayout,
    QSizePolicy,
)
from PySide6.QtCore import Signal, Qt


class SimulatorToolbar(QToolBar):
    """Simülatör kontrollerini barındıran üst toolbar.

    Signals:
        start_requested: Simülasyonu başlat.
        stop_requested: Simülasyonu durdur.
        frequency_changed: Frekans değişti (Hz).
        noise_changed: Gürültü seviyesi değişti (0-1).
        fps_changed: Güncelleme hızı değişti (ms).
    """

    start_requested = Signal()
    stop_requested = Signal()
    frequency_changed = Signal(float)
    noise_changed = Signal(float)
    fps_changed = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("Kontroller", parent)
        self._is_running: bool = False
        self._setup_ui()
        self.setMovable(False)

    def _setup_ui(self) -> None:
        """Toolbar widget'larını oluştur."""
        self.setStyleSheet("""
            QToolBar {
                background: #1e1e2e;
                border-bottom: 1px solid #333;
                padding: 4px 8px;
                spacing: 8px;
            }
        """)

        # ── Start/Stop butonu ─────────────────────────────────────────
        self._start_stop_btn = QPushButton("▶  Başlat")
        self._start_stop_btn.setFixedSize(120, 34)
        self._start_stop_btn.clicked.connect(self._toggle_simulation)
        self._update_button_style(False)
        self.addWidget(self._start_stop_btn)

        self.addSeparator()

        # ── Frekans kontrolü ──────────────────────────────────────────
        freq_container = self._make_control_group(
            "Frekans (Hz):", self._create_frequency_spin()
        )
        self.addWidget(freq_container)

        self.addSeparator()

        # ── Gürültü kontrolü ──────────────────────────────────────────
        noise_container = self._make_control_group(
            "Gürültü:", self._create_noise_spin()
        )
        self.addWidget(noise_container)

        self.addSeparator()

        # ── FPS kontrolü ──────────────────────────────────────────────
        fps_container = self._make_control_group(
            "FPS:", self._create_fps_spin()
        )
        self.addWidget(fps_container)

        # ── FPS göstergesi (sağda) ────────────────────────────────────
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.addWidget(spacer)

        self._fps_label = QLabel("FPS: --")
        self._fps_label.setStyleSheet(
            "color: #4ecdc4; font-size: 12px; font-weight: bold; padding-right: 8px;"
        )
        self.addWidget(self._fps_label)

    def _make_control_group(self, label_text: str, widget: QWidget) -> QWidget:
        """Etiket + kontrol widget'ından oluşan bir grup oluştur."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        label = QLabel(label_text)
        label.setStyleSheet("color: #aaa; font-size: 11px;")
        layout.addWidget(label)
        layout.addWidget(widget)

        return container

    def _create_frequency_spin(self) -> QDoubleSpinBox:
        """Frekans spin box'ı oluştur."""
        spin = QDoubleSpinBox()
        spin.setRange(10.0, 2000.0)
        spin.setValue(100.0)
        spin.setSuffix(" Hz")
        spin.setSingleStep(10.0)
        spin.setFixedWidth(110)
        spin.setStyleSheet(self._spin_style())
        spin.valueChanged.connect(self.frequency_changed.emit)
        return spin

    def _create_noise_spin(self) -> QDoubleSpinBox:
        """Gürültü spin box'ı oluştur."""
        spin = QDoubleSpinBox()
        spin.setRange(0.0, 1.0)
        spin.setValue(0.15)
        spin.setSingleStep(0.05)
        spin.setDecimals(2)
        spin.setFixedWidth(80)
        spin.setStyleSheet(self._spin_style())
        spin.valueChanged.connect(self.noise_changed.emit)
        return spin

    def _create_fps_spin(self) -> QSpinBox:
        """FPS spin box'ı oluştur."""
        spin = QSpinBox()
        spin.setRange(5, 60)
        spin.setValue(30)
        spin.setSuffix(" fps")
        spin.setFixedWidth(80)
        spin.setStyleSheet(self._spin_style())
        spin.valueChanged.connect(lambda v: self.fps_changed.emit(int(1000 / max(1, v))))
        return spin

    @staticmethod
    def _spin_style() -> str:
        """Spin box'lar için ortak stil."""
        return """
            QSpinBox, QDoubleSpinBox {
                background: #2a2a3d;
                color: #e0e0e0;
                border: 1px solid #444;
                border-radius: 4px;
                padding: 4px;
                font-size: 11px;
            }
            QSpinBox::up-button, QDoubleSpinBox::up-button,
            QSpinBox::down-button, QDoubleSpinBox::down-button {
                width: 16px;
                background: #333;
                border: none;
            }
        """

    def _toggle_simulation(self) -> None:
        """Simülasyonu başlat veya durdur."""
        self._is_running = not self._is_running
        if self._is_running:
            self.start_requested.emit()
            self._start_stop_btn.setText("⏹  Durdur")
        else:
            self.stop_requested.emit()
            self._start_stop_btn.setText("▶  Başlat")
        self._update_button_style(self._is_running)

    def _update_button_style(self, running: bool) -> None:
        """Buton stilini duruma göre güncelle."""
        if running:
            self._start_stop_btn.setStyleSheet("""
                QPushButton {
                    background: #ef4444;
                    color: white;
                    font-weight: bold;
                    font-size: 13px;
                    border: none;
                    border-radius: 6px;
                }
                QPushButton:hover { background: #dc2626; }
            """)
        else:
            self._start_stop_btn.setStyleSheet("""
                QPushButton {
                    background: #22c55e;
                    color: white;
                    font-weight: bold;
                    font-size: 13px;
                    border: none;
                    border-radius: 6px;
                }
                QPushButton:hover { background: #16a34a; }
            """)

    def update_fps_display(self, fps: float) -> None:
        """FPS göstergesini güncelle."""
        self._fps_label.setText(f"FPS: {fps:.0f}")
