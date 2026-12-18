"""Filesystem locations used by the package (data files and the web interface)."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent  # analisis/
DATOS = RAIZ / "datos"
CURVAS = DATOS / "curvas_potencia"
ANEMOMETRICO = DATOS / "anemometrico.csv"
GWA_CACHE = DATOS / "gwa_cache"
WEB = RAIZ / "web"
