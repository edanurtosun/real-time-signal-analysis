"""Spectrum (frekans–magnitude) grafik widget'ı."""

from __future__ import annotations

import pyqtgraph as pg
from PySide6.QtWidgets import QWidget

from core.data_models import SignalData
from utils.constants import GraphType, COLOR_SPECTRUM
from widgets.graphs.base_graph import BaseGraph


class SpectrumGraph(BaseGraph):
    """Frekans domeninde magnitude spektrumunu gösteren grafik.

    FFT sonucu olan frekans-magnitude verisini dB cinsinden çizer.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_plot()

    def graph_type(self) -> GraphType:
        return GraphType.SPECTRUM

    def _setup_plot(self) -> None:
        """Spektrum eğrisini oluştur."""
        plot_item = self._plot_widget.getPlotItem()
        plot_item.setLabel("bottom", "Frekans", units="Hz")
        plot_item.setLabel("left", "Magnitude", units="dB")

        # Spektrum fill eğrisi
        self._curve = self._plot_widget.plot(
            pen=pg.mkPen(color=COLOR_SPECTRUM, width=1.5),
            fillLevel=-100,
            fillBrush=pg.mkBrush(color=COLOR_SPECTRUM + "30"),
        )

    def update_data(self, data: SignalData) -> None:
        """FFT magnitude verisiyle spektrumu güncelle."""
        if data.freq_axis.size == 0:
            return
        self._curve.setData(data.freq_axis, data.magnitude)
