"""Sinyal simülatörü – QThread tabanlı, thread-safe veri üretimi.

Sinüs + gürültü ile I/Q verisi, FFT ile spektrum ve
rastgele QPSK semboller ile constellation verisi üretir.
"""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QThread, Signal, QTimer, QMutex, QMetaObject, Qt, Q_ARG

from core.data_models import SignalData
from utils.constants import (
    DEFAULT_SAMPLE_RATE,
    DEFAULT_FREQUENCY,
    DEFAULT_NOISE_LEVEL,
    DEFAULT_NUM_SYMBOLS,
    DEFAULT_UPDATE_INTERVAL_MS,
    WAVEFORM_BUFFER_SIZE,
)


class SimulatorThread(QThread):
    """Arka plan thread'inde düzenli sinyal verisi üreten sınıf.

    Qt Signal/Slot mekanizmasıyla ana thread'e veri gönderir.
    UI thread'i bloke etmeden 10-30 FPS güncelleme sağlar.

    Signals:
        data_ready: Yeni veri hazır olduğunda yayınlanır.
    """

    data_ready = Signal(object)  # SignalData nesnesi gönderir

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._mutex = QMutex()
        self._running: bool = False
        self._timer: QTimer | None = None

        # Ayarlanabilir parametreler
        self._sample_rate: int = DEFAULT_SAMPLE_RATE
        self._frequency: float = DEFAULT_FREQUENCY
        self._noise_level: float = DEFAULT_NOISE_LEVEL
        self._num_symbols: int = DEFAULT_NUM_SYMBOLS
        self._update_interval_ms: int = DEFAULT_UPDATE_INTERVAL_MS

        # Faz takibi – sürekli dalga için
        self._phase: float = 0.0

    # ── Parametre ayarlama (thread-safe) ──────────────────────────────────

    def set_frequency(self, freq: float) -> None:
        """Sinyal frekansını ayarla (Hz)."""
        self._mutex.lock()
        self._frequency = freq
        self._mutex.unlock()

    def set_noise_level(self, level: float) -> None:
        """Gürültü seviyesini ayarla (0.0 – 1.0)."""
        self._mutex.lock()
        self._noise_level = max(0.0, min(1.0, level))
        self._mutex.unlock()

    def set_sample_rate(self, rate: int) -> None:
        """Örnekleme frekansını ayarla (Hz)."""
        self._mutex.lock()
        self._sample_rate = rate
        self._mutex.unlock()

    def set_update_interval(self, ms: int) -> None:
        """Güncelleme aralığını ayarla (milisaniye)."""
        self._mutex.lock()
        self._update_interval_ms = max(16, ms)  # minimum ~60 FPS
        interval = self._update_interval_ms
        self._mutex.unlock()
        # Timer'ı worker thread üzerinden güvenle güncelle
        if self._timer is not None:
            QMetaObject.invokeMethod(
                self._timer, "setInterval",
                Qt.ConnectionType.QueuedConnection,
                Q_ARG(int, interval),
            )

    # ── Thread yaşam döngüsü ─────────────────────────────────────────────

    def run(self) -> None:
        """Thread başladığında çağrılır – kendi event-loop'unu kurar."""
        self._running = True
        timer = QTimer()
        timer.setInterval(self._update_interval_ms)
        timer.timeout.connect(self._generate_data)

        # Thread bittiğinde timer'ı kendi thread'inde temizle
        self.finished.connect(timer.stop)
        self.finished.connect(timer.deleteLater)

        self._timer = timer
        timer.start()
        self.exec()  # Event loop başlat

    def stop(self) -> None:
        """Simülasyonu güvenli şekilde durdur."""
        self._running = False
        self.quit()
        self.wait(3000)
        self._timer = None

    # ── Veri üretimi ─────────────────────────────────────────────────────

    def _generate_data(self) -> None:
        """Tek frame'lik sinyal verisi üret ve signal ile yayınla."""
        if not self._running:
            return

        self._mutex.lock()
        sample_rate = self._sample_rate
        frequency = self._frequency
        noise_level = self._noise_level
        num_symbols = self._num_symbols
        self._mutex.unlock()

        n_samples = WAVEFORM_BUFFER_SIZE

        # ── Zaman ekseni ──────────────────────────────────────────────
        t = np.arange(n_samples) / sample_rate

        # ── I/Q Waveform verisi ───────────────────────────────────────
        phase_increment = 2.0 * np.pi * frequency * t
        i_data = np.cos(phase_increment + self._phase) + noise_level * np.random.randn(n_samples)
        q_data = np.sin(phase_increment + self._phase) + noise_level * np.random.randn(n_samples)

        # Fazı ilerlet (süreklilik için)
        self._phase += 2.0 * np.pi * frequency * n_samples / sample_rate
        self._phase %= 2.0 * np.pi

        # ── Spektrum (FFT) ────────────────────────────────────────────
        complex_signal = i_data + 1j * q_data
        fft_result = np.fft.fft(complex_signal)
        fft_magnitude = np.abs(fft_result[: n_samples // 2])
        fft_magnitude_db = 20.0 * np.log10(fft_magnitude + 1e-12)
        freq_axis = np.fft.fftfreq(n_samples, d=1.0 / sample_rate)[: n_samples // 2]

        # ── Constellation (QPSK) ─────────────────────────────────────
        qpsk_symbols = np.array([1 + 1j, 1 - 1j, -1 + 1j, -1 - 1j]) / np.sqrt(2)
        indices = np.random.randint(0, 4, size=num_symbols)
        symbols = qpsk_symbols[indices]
        constellation_i = symbols.real + noise_level * 0.3 * np.random.randn(num_symbols)
        constellation_q = symbols.imag + noise_level * 0.3 * np.random.randn(num_symbols)

        # ── Veri paketi oluştur ve gönder ─────────────────────────────
        signal_data = SignalData(
            time=t,
            i_data=i_data,
            q_data=q_data,
            freq_axis=freq_axis,
            magnitude=fft_magnitude_db,
            constellation_i=constellation_i,
            constellation_q=constellation_q,
            sample_rate=sample_rate,
        )

        self.data_ready.emit(signal_data)
