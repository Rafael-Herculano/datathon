import json
import re
import anthropic
from typing import Dict, List, Optional
from data_loader import format_applicant_for_prompt


client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-20250514"


def analyze_job_description(job_text: str) -> Dict:
    """
    Extrai informações estruturadas da descrição da vaga.
    """
    prompt = f"""Analise a descrição de vaga abaixo e extraia as informações em JSON.
Retorne APENAS o JSON, sem explicações, sem blocos de código, sem markdown.

Descrição da Vaga:
{job_text}

Formato esperado:
{{
  "titulo_vaga": "string",
  "nivel_experiencia": "Junior/Pleno/Sênior/Não especificado",
  "habilidades_obrigatorias": ["lista de habilidades técnicas obrigatórias"],
  "habilidades_desejaveis": ["lista de habilidades técnicas desejáveis"],
  "responsabilidades": ["principais responsabilidades"],
  "perfil_comportamental": ["características comportamentais desejadas"],
  "idiomas": ["idiomas exigidos"],
  "regime": "CLT/PJ/Ambos/Não especificado",
  "resumo_vaga": "breve resumo da vaga em 2-3 frases"
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    # Remove blocos de código markdown caso existam
    raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("```").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback simples
        return {
            "titulo_vaga": "Não identificado",
            "nivel_experiencia": "Não especificado",
            "habilidades_obrigatorias": [],
            "habilidades_desejaveis": [],
            "responsabilidades": [],
            "perfil_comportamental": [],
            "idiomas": [],
            "regime": "Não especificado",
            "resumo_vaga": job_text[:300]
        }


def match_single_applicant(applicant: Dict, job_description: str, job_parsed: Dict) -> Dict:
    """
    Analisa o match de um candidato com a vaga.
    """
    applicant_text = format_applicant_for_prompt(applicant)

    prompt = f"""Você é um especialista em recrutamento e seleção de TI. Analise o match entre o candidato e a vaga abaixo.
Retorne APENAS um JSON válido, sem blocos de código, sem texto adicional.

=== VAGA ===
{job_description}

=== CANDIDATO ===
{applicant_text}

Retorne exatamente neste formato:
{{
  "id": "{applicant.get('id')}",
  "nome": "{applicant.get('nome')}",
  "score_total": <número inteiro de 0 a 100>,
  "score_tecnico": <número inteiro de 0 a 100>,
  "score_experiencia": <número inteiro de 0 a 100>,
  "score_idiomas": <número inteiro de 0 a 100>,
  "score_disponibilidade": <número inteiro de 0 a 100>,
  "habilidades_match": ["habilidades que o candidato tem e a vaga pede"],
  "habilidades_faltantes": ["habilidades que a vaga pede e o candidato não tem"],
  "pontos_fortes": ["lista de 3 a 5 pontos fortes em relação à vaga"],
  "pontos_fracos": ["lista de 2 a 4 pontos de atenção ou lacunas em relação à vaga"],
  "resumo_analise": "parágrafo de 3-4 frases explicando o match do candidato com a vaga",
  "recomendacao": "Altamente Recomendado / Recomendado / Recomendado com Ressalvas / Não Recomendado"
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("```").strip()

    try:
        result = json.loads(raw)
        # Garante que o id e nome estão corretos
        result["id"] = applicant.get("id")
        result["nome"] = applicant.get("nome")
        result["email"] = applicant.get("email", "")
        result["nivel"] = applicant.get("nivel", "")
        result["experiencia_anos"] = applicant.get("experiencia_anos", 0)
        result["pretensao_salarial"] = applicant.get("pretensao_salarial", 0)
        result["disponibilidade"] = applicant.get("disponibilidade", "")
        result["regime"] = applicant.get("regime", "")
        return result
    except json.JSONDecodeError:
        # Fallback com score 0
        return {
            "id": applicant.get("id"),
            "nome": applicant.get("nome"),
            "email": applicant.get("email", ""),
            "nivel": applicant.get("nivel", ""),
            "experiencia_anos": applicant.get("experiencia_anos", 0),
            "pretensao_salarial": applicant.get("pretensao_salarial", 0),
            "disponibilidade": applicant.get("disponibilidade", ""),
            "regime": applicant.get("regime", ""),
            "score_total": 0,
            "score_tecnico": 0,
            "score_experiencia": 0,
            "score_idiomas": 0,
            "score_disponibilidade": 0,
            "habilidades_match": [],
            "habilidades_faltantes": [],
            "pontos_fortes": ["Não foi possível analisar"],
            "pontos_fracos": ["Erro na análise"],
            "resumo_analise": "Erro ao processar análise deste candidato.",
            "recomendacao": "Não Recomendado"
        }


def match_all_applicants(
    applicants: List[Dict],
    job_description: str,
    job_parsed: Dict,
    progress_callback=None
) -> List[Dict]:
    """
    Analisa o match de todos os candidatos com a vaga.
    Retorna lista ordenada por score_total (decrescente).
    """
    results = []
    total = len(applicants)

    for i, applicant in enumerate(applicants):
        if progress_callback:
            progress_callback(i, total, applicant.get("nome", ""))

        result = match_single_applicant(applicant, job_description, job_parsed)
        results.append(result)

    # Ordena por score total (maior primeiro)
    results.sort(key=lambda x: x.get("score_total", 0), reverse=True)

    # Adiciona ranking
    for rank, result in enumerate(results, start=1):
        result["ranking"] = rank

    return results


def analyze_uploaded_resume(pdf_text: str, job_description: str) -> Dict:
    """
    Analisa um currículo enviado via PDF contra a vaga.
    """
    prompt = f"""Você é um especialista em recrutamento de TI. Analise o currículo abaixo e faça o match com a vaga.
Retorne APENAS um JSON válido, sem blocos de código, sem texto adicional.

=== VAGA ===
{job_description}

=== CURRÍCULO (extraído de PDF) ===
{pdf_text[:4000]}

Retorne exatamente neste formato:
{{
  "id": "upload",
  "nome": "<nome extraído do currículo ou 'Candidato via Upload'>",
  "email": "<email extraído ou ''>",
  "nivel": "<nível inferido: Júnior/Pleno/Sênior>",
  "experiencia_anos": <número estimado de anos de experiência>,
  "pretensao_salarial": 0,
  "disponibilidade": "Não informado",
  "regime": "Não informado",
  "score_total": <número inteiro de 0 a 100>,
  "score_tecnico": <número inteiro de 0 a 100>,
  "score_experiencia": <número inteiro de 0 a 100>,
  "score_idiomas": <número inteiro de 0 a 100>,
  "score_disponibilidade": 50,
  "habilidades_match": ["habilidades que o candidato tem e a vaga pede"],
  "habilidades_faltantes": ["habilidades que a vaga pede e o candidato não tem"],
  "pontos_fortes": ["lista de 3 a 5 pontos fortes em relação à vaga"],
  "pontos_fracos": ["lista de 2 a 4 pontos de atenção ou lacunas em relação à vaga"],
  "resumo_analise": "parágrafo de 3-4 frases explicando o match do candidato com a vaga",
  "recomendacao": "Altamente Recomendado / Recomendado / Recomendado com Ressalvas / Não Recomendado"
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("```").strip()

    try:
        result = json.loads(raw)
        result["ranking"] = None
        return result
    except json.JSONDecodeError:
        return {
            "id": "upload",
            "nome": "Candidato via Upload",
            "email": "",
            "nivel": "N/A",
            "experiencia_anos": 0,
            "pretensao_salarial": 0,
            "disponibilidade": "Não informado",
            "regime": "Não informado",
            "score_total": 0,
            "score_tecnico": 0,
            "score_experiencia": 0,
            "score_idiomas": 0,
            "score_disponibilidade": 0,
            "habilidades_match": [],
            "habilidades_faltantes": [],
            "pontos_fortes": [],
            "pontos_fracos": ["Erro ao processar currículo"],
            "resumo_analise": "Não foi possível analisar o currículo enviado.",
            "recomendacao": "Não Recomendado",
            "ranking": None
        }
