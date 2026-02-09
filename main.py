"""Gerçek Zamanlı Sinyal Analizi – Uygulama giriş noktası.

PySide6 (Qt6) + pyqtgraph ile geliştirilmiş masaüstü uygulama.
Çalıştırma: python main.py
"""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from widgets.main_window import MainWindow


def main() -> None:
    """Uygulamayı başlat."""
    # High-DPI desteği
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)

    # Global koyu tema stili
    app.setStyleSheet(_get_global_style())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


def _get_global_style() -> str:
    """Uygulama geneli koyu tema stil tanımı."""
    return """
        QMainWindow {
            background: #0f0f17;
            color: #e0e0e0;
        }
        QToolTip {
            background: #2a2a3d;
            color: #e0e0e0;
            border: 1px solid #444;
            padding: 4px;
            border-radius: 4px;
        }
        QScrollBar:vertical {
            background: #1a1a2e;
            width: 8px;
        }
        QScrollBar::handle:vertical {
            background: #555;
            border-radius: 4px;
            min-height: 20px;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
    """


if __name__ == "__main__":
    main()
