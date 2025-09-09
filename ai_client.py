from openai import OpenAI

class AIClient:
    """Cliente de IA compatível com o sistema (ui.py, ai_prescription_helper.py)."""

    def __init__(self, api_key=None, model=None):
        self.client = OpenAI(api_key=(api_key or "SUA_CHAVE_AQUI"))
        self.model = model or "gpt-4o-mini"

        # 🔹 Cria alias para compatibilidade com código antigo
        class _Chat:
            def __init__(self, outer):
                self.outer = outer
                self.completions = self
            def create(self, model, messages, temperature=0.2):
                # Converte para formato responses
                resp = outer.client.responses.create(
                    model=model,
                    input=messages,
                    temperature=temperature,
                )
                return type("Resp", (), {
                    "choices":[type("Choice", (), {
                        "message": type("Msg", (), {
                            "content": getattr(resp, "output_text", "")
                        })()
                    })()]
                })
        outer = self
        self.client.chat = _Chat(self)

    # --------------------------
    def _extract_text(self, resp):
        text = getattr(resp, "output_text", "") or ""
        if not text:
            for item in getattr(resp, "output", []) or []:
                for c in getattr(item, "content", []) or []:
                    if getattr(c, "type", "") == "output_text" and getattr(c, "text", ""):
                        text += c.text
        return text.strip()

    def _responses(self, system, user, temperature=0.2):
        return self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
        )

    def generate_text(self, system, user, temperature=0.2):
        resp = self._responses(system, user, temperature)
        return self._extract_text(resp)

    def suggest_diagnoses(self, context):
        # 🔹 Aceita dict ou str
        if isinstance(context, dict):
            context = "\n".join(f"{k}: {v}" for k, v in context.items())
        system = "Você é um assistente clínico objetivo. Liste hipóteses diagnósticas prováveis e próximos passos."
        user = f"Contexto clínico:\n{context}\n\nResponda em tópicos curtos e claros."
        return self.generate_text(system, user, temperature=0.2).splitlines()

    def interpret_exam(self, context):
        if isinstance(context, dict):
            context = "\n".join(f"{k}: {v}" for k, v in context.items())
        system = "Atue como médico assistente. Estruture: resumo, interpretação diagnóstica, condutas, alertas e plano terapêutico inicial."
        user = f"Dados do exame e contexto:\n{context}"
        return self.generate_text(system, user, temperature=0.2)
