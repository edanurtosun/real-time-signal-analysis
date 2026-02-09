# Gerçek Zamanlı Sinyal Analizi

PySide6 (Qt6) + pyqtgraph ile geliştirilmiş masaüstü uygulaması.  
I/Q sinyal verilerini gerçek zamanlı olarak Waveform, Spectrum ve Constellation grafikleriyle görselleştirir.

---

## Hızlı Başlangıç

### Gereksinimler

- Python 3.9+
- macOS / Windows / Linux

### Kurulum

```bash
# Virtual environment oluşturun
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# Uygulamayı çalıştırın
python main.py
```

### PyInstaller ile Paketleme

```bash
pip install pyinstaller
pyinstaller signal_analyzer.spec
# Çıktı: dist/signal_analyzer/ dizininde
```

---

## Kullanım

1. **Başlat**: Toolbar'daki yeşil "▶ Başlat" butonuna tıklayın.
2. **Grafik Ekle**: Alt preview bar'dan bir grafik tipini sürükleyip workspace grid'ine bırakın.
3. **Workspace**: "+" butonu ile yeni workspace tab'ı açın; her tab bağımsız bir grid'e sahiptir.
4. **Ayarlar**: Toolbar'dan frekans, gürültü seviyesi ve FPS değerlerini ayarlayın.
5. **Grafik Kaldır**: Grafik üzerinde sağ tık → "Grafiği Kaldır".
6. **Durdur**: Kırmızı "⏹ Durdur" butonuyla simülasyonu durdurun.

---

## Mimari Kararlar

### Thread-Safe Veri Akışı
- **SimulatorThread** (QThread) arka plan thread'inde veri üretir.
- Qt Signal/Slot mekanizmasıyla ana UI thread'e güvenli veri aktarımı yapılır.
- UI thread'de hiçbir ağır hesaplama yapılmaz; tüm veri üretimi (sinüs, FFT, QPSK) worker thread'dedir.
- QMutex ile parametre güncellemeleri thread-safe tutulur.

### Veri Üretimi
- **Waveform**: `I = cos(2πft + φ) + noise`, `Q = sin(2πft + φ) + noise` – sürekli faz takibiyle.
- **Spectrum**: I/Q karmaşık sinyalin FFT'si, dB cinsinden magnitude.
- **Constellation**: Rastgele QPSK sembolleri + gürültü (4 sembol noktası).

### Drag & Drop Mekanizması
- Preview bar'daki kartlar QMimeData ile drag başlatır (custom MIME tipi: `application/x-graph-type`).
- Workspace grid hücreleri `dragEnterEvent` / `dropEvent` ile drop kabul eder.
- Her hücre bağımsızdır; grafik eklenince placeholder gizlenir.

### Modüler Yapı
```
project/
├── main.py                  # Giriş noktası
├── core/
│   ├── simulator.py         # QThread sinyal simülatörü
│   ├── data_models.py       # SignalData dataclass
│   └── udp_receiver.py      # Bonus: UDP veri kaynağı
├── widgets/
│   ├── main_window.py       # Ana pencere
│   ├── toolbar.py           # Üst kontrol toolbar'ı
│   ├── workspace_manager.py # Tab yöneticisi
│   ├── workspace.py         # 2x4 grid workspace
│   ├── preview_bar.py       # Alt drag kaynağı bar
│   └── graphs/
│       ├── base_graph.py    # Soyut temel grafik
│       ├── waveform_graph.py
│       ├── spectrum_graph.py
│       └── constellation_graph.py
└── utils/
    └── constants.py         # Sabitler ve yapılandırma
```

### Performans
- pyqtgraph ile donanım hızlandırmalı grafik çizimi.
- Ayarlanabilir güncelleme hızı (5–60 FPS, varsayılan 30 FPS).
- Toolbar'da anlık FPS göstergesi ile performans takibi.

---

## Bonus Özellikler

- **Koyu Tema**: Modern, göz dostu dark UI.
- **UDP Veri Kaynağı**: `core/udp_receiver.py` – port 5005 üzerinden JSON formatında harici sinyal verisi kabul eder.
- **FPS Göstergesi**: Toolbar'da gerçek zamanlı FPS değeri.
- **Ayarlanabilir Parametreler**: Frekans (10-2000 Hz), gürültü (0-1), FPS (5-60).
- **Grafik Kaldırma**: Sağ tık menüsüyle grafik hücresini temizleme.
- **Çoklu Workspace**: Tab sistemiyle bağımsız çalışma alanları.

---

## Test

Uygulama şu şekilde test edilmiştir:

1. **Manuel UI Testi**: Tüm grafik tipleri sürüklenip bırakılarak doğrulandı.
2. **Thread Stabilitesi**: Uzun süreli çalışmalarda (5+ dk) memory leak ve UI donması kontrol edildi.
3. **Drag & Drop**: Preview bar'dan tüm hücrelere grafik ekleme/kaldırma test edildi.
4. **Workspace Yönetimi**: Tab oluşturma, kapatma, geçiş işlemleri doğrulandı.
5. **Parametre Değişiklikleri**: Çalışma sırasında frekans/gürültü/FPS değişimi test edildi.

---

## UDP Veri Kaynağı Kullanımı (Bonus)

UDP üzerinden veri göndermek için:

```python
import json
import socket
import numpy as np

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
t = np.linspace(0, 1, 1024)
data = {
    "i_data": (np.cos(2 * np.pi * 100 * t)).tolist(),
    "q_data": (np.sin(2 * np.pi * 100 * t)).tolist(),
    "sample_rate": 4096
}
sock.sendto(json.dumps(data).encode(), ("127.0.0.1", 5005))
```

---

**Doküman Kodu**: TDD-05 | **Teknoloji**: PySide6 + pyqtgraph + NumPy
"# real-time-signal-analysis" 
