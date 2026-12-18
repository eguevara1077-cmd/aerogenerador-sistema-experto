"""python -m aerogenerador <comando>  (run from the `analisis` folder)."""
import sys

from .interfaces.cli import main

if __name__ == "__main__":
    # Console output in UTF-8 regardless of the Windows code page (accents, °, ρ).
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")
    sys.exit(main())
