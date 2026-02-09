"""Bonus: UDP veri kaynağı – harici veri girişi desteği.

UDP üzerinden JSON formatında sinyal verisi alır.
Beklenen JSON formatı:
{
    "i_data": [float, ...],
    "q_data": [float, ...],
    "sample_rate": int  (opsiyonel)
}
"""

from __future__ import annotations

import json
import socket

import numpy as np
from PySide6.QtCore import QThread, Signal, QMutex

from core.data_models import SignalData
from utils.constants import DEFAULT_SAMPLE_RATE, DEFAULT_NUM_SYMBOLS, WAVEFORM_BUFFER_SIZE


class UDPReceiver(QThread):
    """UDP üzerinden sinyal verisi alan thread.

    Belirtilen port'u dinler ve gelen JSON verisini
    SignalData nesnesine dönüştürerek yayınlar.

    Signals:
        data_ready: Yeni veri hazır olduğunda yayınlanır.
        error_occurred: Hata oluştuğunda mesaj yayınlanır.
    """

    data_ready = Signal(object)
    error_occurred = Signal(str)

    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 5005,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._host = host
        self._port = port
        self._running = False
        self._mutex = QMutex()
        self._socket: socket.socket | None = None

    def run(self) -> None:
        """UDP soketini aç ve veri dinlemeye başla."""
        self._running = True

        try:
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._socket.bind((self._host, self._port))
            self._socket.settimeout(0.5)  # Non-blocking polling
        except OSError as e:
            self.error_occurred.emit(f"UDP soket hatası: {e}")
            return

        while self._running:
            try:
                data, _addr = self._socket.recvfrom(65536)
                self._process_packet(data)
            except socket.timeout:
                continue
            except OSError:
                if self._running:
                    continue
                break

    def stop(self) -> None:
        """Alıcıyı güvenli şekilde durdur."""
        self._running = False
        if self._socket is not None:
            try:
                self._socket.close()
            except OSError:
                pass
        self.quit()
        self.wait(2000)

    def _process_packet(self, raw_data: bytes) -> None:
        """Gelen UDP paketini parse et ve SignalData olarak yayınla."""
        try:
            payload = json.loads(raw_data.decode("utf-8"))

            i_data = np.array(payload.get("i_data", []), dtype=np.float64)
            q_data = np.array(payload.get("q_data", []), dtype=np.float64)
            sample_rate = int(payload.get("sample_rate", DEFAULT_SAMPLE_RATE))

            if i_data.size == 0 or q_data.size == 0:
                return

            n = min(i_data.size, q_data.size)
            i_data = i_data[:n]
            q_data = q_data[:n]

            # Zaman ekseni
            t = np.arange(n) / sample_rate

            # Spektrum
            complex_signal = i_data + 1j * q_data
            fft_result = np.fft.fft(complex_signal)
            fft_magnitude = np.abs(fft_result[: n // 2])
            fft_magnitude_db = 20.0 * np.log10(fft_magnitude + 1e-12)
            freq_axis = np.fft.fftfreq(n, d=1.0 / sample_rate)[: n // 2]

            # Constellation (veriden türet)
            step = max(1, n // DEFAULT_NUM_SYMBOLS)
            constellation_i = i_data[::step]
            constellation_q = q_data[::step]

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

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            self.error_occurred.emit(f"Veri parse hatası: {e}")
