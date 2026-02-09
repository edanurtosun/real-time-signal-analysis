"""Uygulama genelinde kullanılan sabitler, renkler ve boyut tanımları."""

from enum import Enum

# ── Pencere ayarları ──────────────────────────────────────────────────────────
WINDOW_TITLE: str = "Gerçek Zamanlı Sinyal Analizi"
WINDOW_MIN_WIDTH: int = 1280
WINDOW_MIN_HEIGHT: int = 800

# ── Grid ayarları ─────────────────────────────────────────────────────────────
GRID_ROWS: int = 2
GRID_COLS: int = 4
GRID_MAX_GRAPHS: int = GRID_ROWS * GRID_COLS  # 8

# ── Simülatör ayarları ────────────────────────────────────────────────────────
DEFAULT_SAMPLE_RATE: int = 4096          # Hz
DEFAULT_FREQUENCY: float = 100.0         # Hz
DEFAULT_NOISE_LEVEL: float = 0.15
DEFAULT_NUM_SYMBOLS: int = 200
DEFAULT_UPDATE_INTERVAL_MS: int = 33     # ~30 FPS
WAVEFORM_BUFFER_SIZE: int = 1024         # Waveform noktası

# ── Renk paleti ───────────────────────────────────────────────────────────────
COLOR_I: str = "#00d2ff"        # I kanalı – cyan
COLOR_Q: str = "#ff6b6b"        # Q kanalı – kırmızı
COLOR_SPECTRUM: str = "#4ecdc4" # Spektrum – turkuaz
COLOR_SCATTER: str = "#ffe66d"  # Constellation – sarı
COLOR_GRID_BG: str = "#1e1e2e" # Grid arka plan
COLOR_CELL_EMPTY: str = "#2a2a3d"  # Boş hücre
COLOR_CELL_HOVER: str = "#3a3a5d"  # Hover hücre
COLOR_ACCENT: str = "#7c3aed"  # Vurgu rengi

# ── Preview bar ───────────────────────────────────────────────────────────────
PREVIEW_THUMB_WIDTH: int = 180
PREVIEW_THUMB_HEIGHT: int = 100
PREVIEW_BAR_HEIGHT: int = 130

# ── Grafik tipleri ────────────────────────────────────────────────────────────

class GraphType(Enum):
    """Desteklenen grafik tipleri."""
    WAVEFORM = "Waveform"
    SPECTRUM = "Spectrum"
    CONSTELLATION = "Constellation"


# ── MIME tipi (drag & drop) ───────────────────────────────────────────────────
MIME_GRAPH_TYPE: str = "application/x-graph-type"
