# utils_path.py
# Helper para resolver caminhos dentro do .exe (PyInstaller) e em dev.
import os, sys

def rpath(rel: str) -> str:
    """
    Retorna o caminho absoluto para um recurso do projeto.
    Usa sys._MEIPASS quando empacotado pelo PyInstaller.
    Ex.: rpath("assets/logo.png")
    """
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel)
