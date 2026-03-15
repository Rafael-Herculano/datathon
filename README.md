# 🎯 Decision · Match IA — Datathon POSTECH Fase 5

Sistema de recrutamento inteligente que usa IA para fazer o **match** entre vagas e candidatos.

---

## 🚀 Como rodar localmente

### 1. Clone o repositório
```bash
git clone <seu-repositorio>
cd decision-match-ia
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Configure sua API Key da Anthropic
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```
Ou crie um arquivo `.env` na raiz:
```
ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Rode o app
```bash
streamlit run app.py
```

---

## 🌐 Deploy no Streamlit Cloud

1. Faça push do projeto para o GitHub
2. Acesse [share.streamlit.io](https://share.streamlit.io)
3. Conecte seu repositório
4. Em **Secrets**, adicione:
```toml
ANTHROPIC_API_KEY = "sk-ant-..."
```
5. Clique em **Deploy**

---

## 📁 Estrutura do Projeto

```
├── app.py              # Interface Streamlit principal
├── match_engine.py     # Motor de análise com Claude API
├── pdf_reader.py       # Extração de texto de PDFs
├── data_loader.py      # Carregamento da base JSON de candidatos
├── applicants.json     # Base de dados exemplo (6 candidatos)
├── requirements.txt    # Dependências
└── README.md
```

---

## ⚙️ Funcionalidades

| Feature | Descrição |
|---|---|
| 📄 Upload de vaga (PDF) | Extrai texto automaticamente e analisa a vaga |
| ✏️ Vaga em texto | Cole diretamente a descrição da vaga |
| 🤖 Análise com IA | Claude Sonnet analisa cada candidato contra a vaga |
| 📊 Score 0-100 | Avaliação técnica, experiência, idiomas e disponibilidade |
| 🏆 Ranking | Candidatos ordenados por compatibilidade |
| ✅/❌ Pontos fortes/fracos | Análise qualitativa de cada candidato |
| 👤 Currículo avulso | Upload de PDF individual para análise rápida |
| ⬇️ Export JSON | Exporte os resultados para uso externo |

---

## 🗃️ Formato da Base de Candidatos (JSON)

```json
[
  {
    "id": "001",
    "nome": "Nome do Candidato",
    "email": "email@exemplo.com",
    "telefone": "(11) 99999-9999",
    "experiencia_anos": 5,
    "nivel": "Pleno",
    "habilidades": ["Python", "SQL", "Machine Learning"],
    "idiomas": ["Português", "Inglês intermediário"],
    "formacao": "Bacharelado em Ciência da Computação",
    "historico": [
      {
        "empresa": "Empresa XYZ",
        "cargo": "Data Scientist",
        "periodo": "2021-2024",
        "descricao": "Descrição das atividades"
      }
    ],
    "pretensao_salarial": 12000,
    "disponibilidade": "30 dias",
    "regime": "CLT ou PJ",
    "resumo": "Breve resumo profissional"
  }
]
```

---

## 🎓 POSTECH · Datathon Fase 5 — Data Analytics
