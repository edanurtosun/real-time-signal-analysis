"""Sinyal verisi için veri yapıları."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray


@dataclass(slots=True)
class SignalData:
    """Simülatörden gelen tüm sinyal verilerini taşıyan veri yapısı.

    Attributes:
        time: Zaman ekseni dizisi (saniye).
        i_data: I (in-phase) kanal verisi.
        q_data: Q (quadrature) kanal verisi.
        freq_axis: Frekans ekseni dizisi (Hz).
        magnitude: Spektrum magnitude değerleri (dB).
        constellation_i: Constellation I bileşenleri.
        constellation_q: Constellation Q bileşenleri.
        sample_rate: Örnekleme frekansı (Hz).
    """

    time: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    i_data: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    q_data: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    freq_axis: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    magnitude: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    constellation_i: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    constellation_q: NDArray[np.float64] = field(default_factory=lambda: np.array([]))
    sample_rate: int = 4096
