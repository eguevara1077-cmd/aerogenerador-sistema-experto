"""
Wind turbine design: executable reconstruction of the 2000 VP-Expert / VB6 thesis tools.

Layout:
    dominio/       physics and expert rules (density, Weibull, power, AEP, simulator)
    datos/         data access: local CSV tables and external climate APIs
    interfaces/    command line, natural-language assistant, LLM client, web bridge server
    herramientas/  maintenance scripts (validation, traces, data generators)

Run `python -m aerogenerador --help` from the `analisis` folder.
"""

__version__ = "1.1.0"
