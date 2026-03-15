import json
import os
from typing import List, Dict


def load_applicants(json_path: str = "applicants.json") -> List[Dict]:
    """
    Carrega a base de dados de candidatos a partir de um arquivo JSON.
    """
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Base de dados não encontrada: {json_path}")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data


def format_applicant_for_prompt(applicant: Dict) -> str:
    """
    Formata os dados de um candidato em texto estruturado para o prompt da IA.
    """
    habilidades = ", ".join(applicant.get("habilidades", []))
    idiomas = ", ".join(applicant.get("idiomas", []))

    historico_lines = []
    for h in applicant.get("historico", []):
        historico_lines.append(
            f"  - {h.get('cargo')} @ {h.get('empresa')} ({h.get('periodo')}): {h.get('descricao')}"
        )
    historico_str = "\n".join(historico_lines) if historico_lines else "Não informado"

    return f"""
CANDIDATO: {applicant.get('nome', 'N/A')} (ID: {applicant.get('id', 'N/A')})
Nível: {applicant.get('nivel', 'N/A')} | Experiência: {applicant.get('experiencia_anos', 0)} anos
Formação: {applicant.get('formacao', 'N/A')}
Habilidades Técnicas: {habilidades}
Idiomas: {idiomas}
Regime: {applicant.get('regime', 'N/A')} | Disponibilidade: {applicant.get('disponibilidade', 'N/A')}
Pretensão Salarial: R$ {applicant.get('pretensao_salarial', 0):,.0f}
Resumo: {applicant.get('resumo', 'N/A')}
Histórico Profissional:
{historico_str}
""".strip()
