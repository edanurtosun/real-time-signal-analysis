"""Waveform (I/Q zaman domeni) grafik widget'ı."""

from __future__ import annotations

import pyqtgraph as pg
from PySide6.QtWidgets import QWidget

from core.data_models import SignalData
from utils.constants import GraphType, COLOR_I, COLOR_Q
from widgets.graphs.base_graph import BaseGraph


class WaveformGraph(BaseGraph):
    """I ve Q kanallarını zaman domeninde gösteren grafik.

    İki ayrı eğri (I: cyan, Q: kırmızı) ile gerçek zamanlı dalga formu
    görselleştirmesi yapar.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_plot()

    def graph_type(self) -> GraphType:
        return GraphType.WAVEFORM

    def _setup_plot(self) -> None:
        """Waveform eğrilerini oluştur."""
        plot_item = self._plot_widget.getPlotItem()
        plot_item.setLabel("bottom", "Zaman", units="s")
        plot_item.setLabel("left", "Genlik")

        # I kanalı eğrisi
        self._curve_i = self._plot_widget.plot(
            pen=pg.mkPen(color=COLOR_I, width=1.5),
            name="I",
        )
        # Q kanalı eğrisi
        self._curve_q = self._plot_widget.plot(
            pen=pg.mkPen(color=COLOR_Q, width=1.5),
            name="Q",
        )

        # Legend
        legend = plot_item.addLegend(offset=(10, 10))
        legend.setLabelTextSize("9pt")

    def update_data(self, data: SignalData) -> None:
        """I/Q waveform verisiyle eğrileri güncelle."""
        if data.time.size == 0:
            return
        self._curve_i.setData(data.time, data.i_data)
        self._curve_q.setData(data.time, data.q_data)
