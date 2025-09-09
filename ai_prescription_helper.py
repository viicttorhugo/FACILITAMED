# ai_prescription_helper.py
def suggest_prescription_via_ai(ai_client, ctx: dict, prompt_base: str) -> list[str]:
    try:
        content = (
            f"{prompt_base}\n\n"
            f"Paciente: {ctx.get('nome','')} (CPF {ctx.get('cpf','')})\n"
            f"HDA: {ctx.get('hda','')}\n"
            f"Antecedentes: {ctx.get('antecedentes','')}\n"
            f"Alergias: {ctx.get('alergias','')}\n"
            f"Exame físico: {ctx.get('exame_fisico','')}\n"
            f"Vitais: {ctx.get('vitals',{})}\n"
        )
        client = ai_client.client
        model = getattr(ai_client, "model", "gpt-4o-mini")
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role":"system","content":"Assistente clínico para prescrição (atenção básica do SUS)."},
                    {"role":"user","content":content}
                ],
                temperature=0.2,
            )
            text = resp.choices[0].message.content.strip()
        except Exception:
            resp = client.responses.create(
                model=model,
                input=[
                    {"role":"system","content":"Assistente clínico para prescrição (atenção básica do SUS)."},
                    {"role":"user","content":content}
                ],
                temperature=0.2,
            )
            text = getattr(resp, "output_text", "") or ""
            if not text:
                for item in getattr(resp, "output", []) or []:
                    for c in getattr(item, "content", []) or []:
                        if getattr(c, "type", "") == "output_text" and getattr(c, "text", ""):
                            text += c.text
                text = text.strip()
        lines = [l.strip("-• ").strip() for l in (text or "").splitlines() if l.strip()]
        return lines[:8]
    except Exception as e:
        print("AI prescription error:", e)
        return []
