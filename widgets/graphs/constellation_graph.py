"""Constellation (IQ scatter) grafik widget'ı."""

from __future__ import annotations

import pyqtgraph as pg
from PySide6.QtWidgets import QWidget

from core.data_models import SignalData
from utils.constants import GraphType, COLOR_SCATTER
from widgets.graphs.base_graph import BaseGraph


class ConstellationGraph(BaseGraph):
    """IQ düzleminde sembol dağılımını gösteren scatter grafik.

    QPSK sembollerini (veya diğer modülasyon şemalarını)
    I-Q düzleminde görselleştirir.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_plot()

    def graph_type(self) -> GraphType:
        return GraphType.CONSTELLATION

    def _setup_plot(self) -> None:
        """Scatter plot'u oluştur."""
        plot_item = self._plot_widget.getPlotItem()
        plot_item.setLabel("bottom", "I (In-Phase)")
        plot_item.setLabel("left", "Q (Quadrature)")

        # Sabit eksen aralığı – QPSK sembolleri ±1/√2 ≈ ±0.707 civarı
        plot_item.setXRange(-1.5, 1.5, padding=0)
        plot_item.setYRange(-1.5, 1.5, padding=0)
        plot_item.disableAutoRange()

        # Scatter item
        self._scatter = pg.ScatterPlotItem(
            size=6,
            pen=pg.mkPen(None),
            brush=pg.mkBrush(color=COLOR_SCATTER),
            symbol="o",
        )
        self._plot_widget.addItem(self._scatter)

        # Referans ızgara çizgileri
        self._plot_widget.addLine(x=0, pen=pg.mkPen("#444", width=0.5))
        self._plot_widget.addLine(y=0, pen=pg.mkPen("#444", width=0.5))

    def update_data(self, data: SignalData) -> None:
        """Constellation noktalarını güncelle."""
        if data.constellation_i.size == 0:
            return
        self._scatter.setData(data.constellation_i, data.constellation_q)
