"""Ana pencere – tüm bileşenleri birleştiren QMainWindow."""

from __future__ import annotations

import time

from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QStatusBar
from PySide6.QtCore import Qt

from core.data_models import SignalData
from core.simulator import SimulatorThread
from utils.constants import WINDOW_TITLE, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from widgets.toolbar import SimulatorToolbar
from widgets.workspace_manager import WorkspaceManager
from widgets.preview_bar import PreviewBar


class MainWindow(QMainWindow):
    """Uygulamanın ana penceresi.

    Üstte toolbar, ortada sekmeli workspace, altta preview bar içerir.
    Simülatör thread'i yönetir ve veri dağıtımını koordine eder.
    """

    def __init__(self) -> None:
        super().__init__()
        self._simulator: SimulatorThread | None = None
        self._last_frame_time: float = 0.0
        self._frame_count: int = 0
        self._fps: float = 0.0

        self._setup_window()
        self._setup_ui()
        self._connect_signals()

    def _setup_window(self) -> None:
        """Pencere ayarlarını yapılandır."""
        self.setWindowTitle(WINDOW_TITLE)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(1400, 900)
        self.setStyleSheet("QMainWindow { background: #0f0f17; }")

    def _setup_ui(self) -> None:
        """UI bileşenlerini oluştur ve yerleştir."""
        # ── Toolbar ───────────────────────────────────────────────────
        self._toolbar = SimulatorToolbar()
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self._toolbar)

        # ── Central widget ────────────────────────────────────────────
        central = QWidget()
        central.setStyleSheet("background: #0f0f17; color: #e0e0e0;")
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Workspace manager (sekmeli alan)
        self._workspace_manager = WorkspaceManager()
        layout.addWidget(self._workspace_manager, stretch=1)

        # Preview bar (alt bar)
        self._preview_bar = PreviewBar()
        layout.addWidget(self._preview_bar, stretch=0)

        self.setCentralWidget(central)

        # ── Status bar ────────────────────────────────────────────────
        status_bar = QStatusBar()
        status_bar.setStyleSheet(
            "QStatusBar { background: #1e1e2e; color: #888; font-size: 11px; "
            "border-top: 1px solid #333; }"
        )
        status_bar.showMessage("Simülasyonu başlatmak için ▶ butonuna tıklayın")
        self.setStatusBar(status_bar)

    def _connect_signals(self) -> None:
        """Toolbar sinyallerini bağla."""
        self._toolbar.start_requested.connect(self._start_simulation)
        self._toolbar.stop_requested.connect(self._stop_simulation)
        self._toolbar.frequency_changed.connect(self._on_frequency_changed)
        self._toolbar.noise_changed.connect(self._on_noise_changed)
        self._toolbar.fps_changed.connect(self._on_fps_changed)

    # ── Simülasyon kontrolü ───────────────────────────────────────────────

    def _start_simulation(self) -> None:
        """Simülatör thread'ini başlat."""
        if self._simulator is not None and self._simulator.isRunning():
            return

        self._simulator = SimulatorThread()
        self._simulator.data_ready.connect(self._on_data_ready)
        self._simulator.start()

        self._last_frame_time = time.perf_counter()
        self._frame_count = 0
        self.statusBar().showMessage("Simülasyon çalışıyor...")

    def _stop_simulation(self) -> None:
        """Simülatör thread'ini durdur."""
        if self._simulator is not None:
            self._simulator.stop()
            try:
                self._simulator.data_ready.disconnect(self._on_data_ready)
            except RuntimeError:
                pass  # Zaten bağlı değilse
            self._simulator = None

        self._toolbar.update_fps_display(0)
        self.statusBar().showMessage("Simülasyon durduruldu")

    def _on_data_ready(self, data: SignalData) -> None:
        """Simülatörden gelen veriyi tüm grafiklere dağıt."""
        self._workspace_manager.update_all_workspaces(data)
        self._update_fps()

    # ── Parametre değişiklikleri ──────────────────────────────────────────

    def _on_frequency_changed(self, freq: float) -> None:
        """Frekans değişikliğini simülatöre ilet."""
        if self._simulator is not None:
            self._simulator.set_frequency(freq)

    def _on_noise_changed(self, level: float) -> None:
        """Gürültü değişikliğini simülatöre ilet."""
        if self._simulator is not None:
            self._simulator.set_noise_level(level)

    def _on_fps_changed(self, interval_ms: int) -> None:
        """FPS değişikliğini simülatöre ilet."""
        if self._simulator is not None:
            self._simulator.set_update_interval(interval_ms)

    # ── FPS hesaplama ─────────────────────────────────────────────────────

    def _update_fps(self) -> None:
        """Anlık FPS değerini hesapla ve toolbar'a bildir."""
        self._frame_count += 1
        now = time.perf_counter()
        elapsed = now - self._last_frame_time

        if elapsed >= 1.0:
            self._fps = self._frame_count / elapsed
            self._frame_count = 0
            self._last_frame_time = now
            self._toolbar.update_fps_display(self._fps)

    # ── Temizlik ──────────────────────────────────────────────────────────

    def closeEvent(self, event) -> None:
        """Pencere kapanırken simülatörü durdur."""
        self._stop_simulation()
        super().closeEvent(event)
