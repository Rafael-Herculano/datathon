import json
import re
import anthropic
from typing import Dict, List, Optional
from data_loader import format_applicant_for_prompt

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-20250514"


def analyze_job_description(job_text: str) -> Dict:
    """Extrai informações estruturadas da descrição da vaga."""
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
  "idiomas": ["idiomas exigidos com nível"],
  "regime": "CLT/PJ/Ambos/Não especificado",
  "resumo_vaga": "breve resumo da vaga em 2-3 frases"
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("```").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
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


def match_single_applicant(applicant_entry: Dict, job_text: str, job_parsed: Dict) -> Dict:
    """
    Analisa o match de um candidato com a vaga.
    Aceita o formato unificado de get_applicants_da_vaga ou formato legado.
    """
    applicant_text = format_applicant_for_prompt(applicant_entry)

    # Extrai campos de identificação dependendo do formato
    if "applicant_data" in applicant_entry:
        cand_id = applicant_entry.get("codigo", "")
        cand_nome = applicant_entry.get("nome", "N/A")
        cand_situacao = applicant_entry.get("situacao", "")
        status_class = applicant_entry.get("status_class", "neutro")
        data = applicant_entry.get("applicant_data", {})
        info = data.get("infos_basicas", {}) if data else {}
        cand_email = info.get("email", "")
    else:
        cand_id = applicant_entry.get("id", "")
        cand_nome = applicant_entry.get("nome", "N/A")
        cand_situacao = ""
        status_class = "neutro"
        cand_email = applicant_entry.get("email", "")

    prompt = f"""Você é um especialista em recrutamento e seleção de TI. Analise o match entre o candidato e a vaga abaixo.
Retorne APENAS um JSON válido, sem blocos de código, sem texto adicional.

=== VAGA ===
{job_text}

=== CANDIDATO ===
{applicant_text}

Retorne exatamente neste formato:
{{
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
    except json.JSONDecodeError:
        result = {
            "score_total": 0, "score_tecnico": 0, "score_experiencia": 0,
            "score_idiomas": 0, "score_disponibilidade": 0,
            "habilidades_match": [], "habilidades_faltantes": [],
            "pontos_fortes": ["Não foi possível analisar"],
            "pontos_fracos": ["Erro na análise"],
            "resumo_analise": "Erro ao processar análise deste candidato.",
            "recomendacao": "Não Recomendado"
        }

    # Adiciona campos de identificação e histórico
    result["id"] = cand_id
    result["nome"] = cand_nome
    result["email"] = cand_email
    result["situacao_processo"] = cand_situacao
    result["status_class"] = status_class

    return result


def match_all_applicants(
    applicants: List[Dict],
    job_text: str,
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

        result = match_single_applicant(applicant, job_text, job_parsed)
        results.append(result)

    results.sort(key=lambda x: x.get("score_total", 0), reverse=True)

    for rank, result in enumerate(results, start=1):
        result["ranking"] = rank

    return results


def analyze_uploaded_resume(pdf_text: str, job_text: str) -> Dict:
    """Analisa um currículo enviado via PDF contra a vaga."""
    prompt = f"""Você é um especialista em recrutamento de TI. Analise o currículo abaixo e faça o match com a vaga.
Retorne APENAS um JSON válido, sem blocos de código, sem texto adicional.

=== VAGA ===
{job_text}

=== CURRÍCULO (extraído de PDF) ===
{pdf_text[:4000]}

Retorne exatamente neste formato:
{{
  "id": "upload",
  "nome": "<nome extraído do currículo ou 'Candidato via Upload'>",
  "email": "<email extraído ou ''>",
  "nivel": "<nível inferido: Júnior/Pleno/Sênior>",
  "experiencia_anos": <número estimado de anos de experiência>,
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
        result["situacao_processo"] = "Upload"
        result["status_class"] = "neutro"
        return result
    except json.JSONDecodeError:
        return {
            "id": "upload", "nome": "Candidato via Upload", "email": "",
            "nivel": "N/A", "experiencia_anos": 0,
            "score_total": 0, "score_tecnico": 0, "score_experiencia": 0,
            "score_idiomas": 0, "score_disponibilidade": 0,
            "habilidades_match": [], "habilidades_faltantes": [],
            "pontos_fortes": [], "pontos_fracos": ["Erro ao processar currículo"],
            "resumo_analise": "Não foi possível analisar o currículo enviado.",
            "recomendacao": "Não Recomendado",
            "ranking": None, "situacao_processo": "Upload", "status_class": "neutro"
        }
