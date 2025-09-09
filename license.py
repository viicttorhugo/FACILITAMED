
from datetime import datetime

# ================= CONFIGURAR =================
# Troque a data abaixo (DD/MM/AAAA) sempre que quiser renovar a validade.
EXPIRY_DATE = "06/09/2050"
# ==============================================

def is_valid() -> bool:
    try:
        d = datetime.strptime(EXPIRY_DATE, "%d/%m/%Y").date()
        return datetime.now().date() <= d
    except Exception:
        return False

def days_left() -> int:
    try:
        d = datetime.strptime(EXPIRY_DATE, "%d/%m/%Y").date()
    except Exception:
        return -1
    delta = d - datetime.now().date()
    return delta.days
