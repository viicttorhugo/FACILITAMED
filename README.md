
# FacilitaMed — Esqueleto do App (Tkinter + JSON + Licença)

Este projeto contém a arquitetura base do **FacilitaMed**:
- Interface Tkinter (simples e funcional)
- Armazenamento local em JSON (por CPF)
- Geração de documentos **HTML** (atestados e receitas)
- Sistema de **licenciamento mensal** com verificação remota (endpoint placeholder) e modo de teste offline
- Cliente de IA **plugável** (mock heurístico por enquanto)

## Estrutura
```
FacilitaMed/
│  main.py
│  ui.py
│  storage.py
│  license.py
│  ai_client.py
│  documents.py
│  README.md
├─ assets/
│   logo.png
└─ data/
   └─ patients/   # JSONs por CPF
```

## Como rodar
```bash
python main.py
```

> Dica: Para que a logo apareça, mantenha `assets/logo.png` (já incluído).

## Documentos
Por padrão, os documentos são gerados em **HTML** na pasta `saida/`. Eles podem ser impressos direto do navegador.
Se quiser PDF, instale uma lib (ex.: `reportlab` ou use um conversor HTML→PDF) e adapte `documents.py`.

## Licenciamento
- A tela **Licença** permite salvar a **chave** e consultar o **servidor**.
- O endpoint em `license.py` é um **placeholder** (`https://licencas-facilitamed.exemplo.com/verify`).
- O servidor deve responder JSON: `{"ok": true, "expires_at": "YYYY-MM-DD"}`.
- Para testes locais sem servidor, use o botão **"Ativar 30 dias (teste offline)"**.

## Integração com IA
- `ai_client.py` possui a função `suggest_diagnoses(context)`.
- Em produção, substitua pela chamada à sua API de IA (ex.: OpenAI) e valide a licença antes de responder.

## Empacotar em .exe (Windows)
Recomendado usar **PyInstaller**:
```bash
pyinstaller --noconfirm --clean --onefile --add-data "assets{os.pathsep}assets" main.py
```
Se o PyInstaller não reconhecer `Pillow`, adicione:
```bash
pyinstaller --noconfirm --clean --onefile --hidden-import=PIL.ImageTk --add-data "assets{os.pathsep}assets" main.py
```
> Observação: `os.pathsep` vira `;` no Windows e `:` no Linux. No Windows, você pode escrever manualmente: `"assets;assets"`.

## Próximos passos sugeridos
1. Modelar campos de anamnese conforme protocolos da UBS (estruturar JSON com validações).
2. Criar modelos (templates) dos documentos com identidade visual da unidade.
3. Logar auditoria de ações (quem salvou, quando, qual CPF) — arquivo `data/audit.log`.
4. Criptografar dados locais em disco (opcional) e/ou pasta protegida do usuário.
5. Camada de sincronização opcional (quando online) com backup criptografado.


## Campos Clínicos Estruturados
Agora o atendimento salva:
- **HDA**, **Antecedentes**, **Alergias**, **Meds em uso**, **Exame físico**
- **Sinais vitais**: PA, FC, FR, Temp, SpO2, Peso, Altura, IMC
- **Conduta** e **Medicamentos** (para geração de receita)

## IA real (OpenAI)
Defina a variável de ambiente `FACILITAMED_OPENAI_API_KEY` e a função usará o endpoint `/v1/chat/completions`.
O botão **Sugerir hipóteses (IA)** só funciona com **licença ativa**.

## Servidor de Licença (FastAPI de exemplo)
Veja `server_license/README.md`. 


## PDF nativo (ReportLab)
Agora é possível gerar **Atestado (PDF)** e **Receita (PDF)** diretamente. 
Antes, instale:
```bash
pip install reportlab
```
Os arquivos são salvos em `./saida/`.

## Validade por data fixa (sem servidor/sem chave)
- Em `license.py`, altere `EXPIRY_DATE = "DD/MM/AAAA"`.
- Ao vencer, edite a data e gere um novo `.exe`.
- A tela **Dados do Médico** mostra o status (ATIVO/EXPIRADO).



## Chave fixa da OpenAI (para todos os usuários)
- Edite `ai_client.py` e substitua `HARDCODED_API_KEY = "sk-COLOQUE_SUA_CHAVE_FIXA_AQUI"` pela sua chave real.
- Opcionalmente, crie um arquivo `data/openai_key.txt` contendo apenas a chave — esse arquivo **tem prioridade** sobre a variável embutida.
