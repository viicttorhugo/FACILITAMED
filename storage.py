from __future__ import annotations
from pathlib import Path
import json
from datetime import datetime

DATA_ROOT = Path("data")
PATIENTS_DIR = DATA_ROOT / "patients"
PATIENTS_DIR.mkdir(parents=True, exist_ok=True)

class PatientStore:
    """Armazena pacientes e visitas em arquivos locais JSON por CPF."""

    def __init__(self):
        self.root = PATIENTS_DIR

    # ---------- util ----------
    def _norm_cpf(self, cpf: str) -> str:
        cpf = (cpf or "").strip()
        return "".join(ch for ch in cpf if ch.isdigit()) or cpf

    def _path(self, cpf: str) -> Path:
        cpfn = self._norm_cpf(cpf)
        return self.root / f"{cpfn}.json"

    def _load(self, cpf: str) -> dict:
        p = self._path(cpf)
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                # arquivo corrompido -> backup e recomeça
                bkp = p.with_suffix(".bak.json")
                try:
                    bkp.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
                except Exception:
                    pass
        return {}

    def _save(self, cpf: str, rec: dict) -> None:
        p = self._path(cpf)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(p)

    # ---------- API pública ----------
    def get_patient(self, cpf: str) -> dict | None:
        rec = self._load(cpf)
        if not rec:
            return None
        # normaliza estrutura
        rec.setdefault("cpf", self._norm_cpf(cpf))
        rec.setdefault("nome", rec.get("nome",""))
        rec.setdefault("visitas", rec.get("visitas", []))
        return rec

    def save_visit(self, record: dict, visita: dict) -> dict:
        """Cria/atualiza paciente e adiciona visita no final."""
        cpf = self._norm_cpf(record.get("cpf",""))
        if not cpf:
            raise ValueError("CPF é obrigatório para salvar visita.")
        rec = self._load(cpf)
        if not rec:
            rec = {"cpf": cpf, "nome": record.get("nome",""), "visitas": []}
        else:
            # se nome novo vier preenchido, atualiza
            if record.get("nome"):
                rec["nome"] = record["nome"]
            rec.setdefault("visitas", [])

        # carimba timestamp se não tiver
        visita = dict(visita or {})
        visita.setdefault("ts", datetime.now().isoformat(timespec="seconds"))

        rec["visitas"].append(visita)
        self._save(cpf, rec)
        return rec

    def list_patients(self) -> list[str]:
        """Retorna lista de CPFs salvos (strings)."""
        return [p.stem for p in self.root.glob("*.json")]

    def update_last_visit(self, cpf: str, patch: dict) -> dict | None:
        """Atualiza em disco a ÚLTIMA visita do paciente, mesclando com `patch`.
        Retorna o registro atualizado ou None se inexistente."""
        cpfn = self._norm_cpf(cpf or "")
        if not cpfn:
            raise ValueError("CPF é obrigatório para atualizar visita.")
        rec = self._load(cpf)
        if not rec or not isinstance(rec.get("visitas"), list) or not rec["visitas"]:
            return None
        # garante estrutura mínima
        rec.setdefault("cpf", cpfn)
        rec.setdefault("nome", rec.get("nome",""))
        # aplica patch na última visita
        last = rec["visitas"][-1]
        if not isinstance(last, dict):
            last = {}
            rec["visitas"][-1] = last
        for k, v in (patch or {}).items():
            last[k] = v
        self._save(cpf, rec)
        return rec
