import json
import os
from typing import List, Dict, Optional, Tuple


# ─── Loaders ──────────────────────────────────────────────────────────────────

def load_vagas(json_path: str = "vagas.json") -> Dict:
    """Carrega o vagas.json da Decision (chaveado por código da vaga)."""
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Arquivo não encontrado: {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_prospects(json_path: str = "prospects.json") -> Dict:
    """Carrega o prospects.json da Decision (chaveado por código da vaga)."""
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Arquivo não encontrado: {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_applicants(json_path: str = "applicants.json") -> Dict:
    """Carrega o applicants.json da Decision (chaveado por código do candidato)."""
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Arquivo não encontrado: {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Helpers de vaga ──────────────────────────────────────────────────────────

def get_vagas_options(vagas: Dict) -> List[Tuple[str, str]]:
    """
    Retorna lista de (codigo, label) para exibição no dropdown.
    Ordena por código decrescente (vagas mais recentes primeiro).
    """
    options = []
    for codigo, vaga in vagas.items():
        titulo = vaga.get("informacoes_basicas", {}).get("titulo_vaga", "").strip()
        cliente = vaga.get("informacoes_basicas", {}).get("cliente", "").strip()
        if titulo:
            label = f"[{codigo}] {titulo}"
            if cliente:
                label += f" · {cliente}"
            options.append((codigo, label))
    options.sort(key=lambda x: int(x[0]) if x[0].isdigit() else 0, reverse=True)
    return options


def format_vaga_for_prompt(codigo: str, vagas: Dict) -> str:
    """Formata os dados de uma vaga em texto estruturado para o prompt da IA."""
    vaga = vagas.get(str(codigo), {})
    info = vaga.get("informacoes_basicas", {})
    perfil = vaga.get("perfil_vaga", {})

    titulo = info.get("titulo_vaga", "N/A")
    cliente = info.get("cliente", "N/A")
    tipo_contratacao = info.get("tipo_contratacao", "N/A")
    nivel = perfil.get("nivel profissional", perfil.get("nivel_profissional", "N/A"))
    nivel_academico = perfil.get("nivel_academico", "N/A")
    nivel_ingles = perfil.get("nivel_ingles", "N/A")
    nivel_espanhol = perfil.get("nivel_espanhol", "N/A")
    areas = perfil.get("areas_atuacao", "N/A")
    atividades = perfil.get("principais_atividades", "N/A")
    competencias = perfil.get("competencia_tecnicas_e_comportamentais", "N/A")
    observacoes = perfil.get("demais_observacoes", "")
    cidade = perfil.get("cidade", "")
    estado = perfil.get("estado", "")
    localizacao = f"{cidade}/{estado}" if cidade and estado else cidade or estado or "N/A"

    return f"""VAGA: {titulo} (Código: {codigo})
Cliente: {cliente}
Contratação: {tipo_contratacao} | Nível: {nivel} | Local: {localizacao}
Formação requerida: {nivel_academico}
Inglês: {nivel_ingles} | Espanhol: {nivel_espanhol}
Áreas de Atuação: {areas}

PRINCIPAIS ATIVIDADES:
{atividades}

COMPETÊNCIAS TÉCNICAS E COMPORTAMENTAIS:
{competencias}

OBSERVAÇÕES:
{observacoes}""".strip()


# ─── Helpers de prospects ─────────────────────────────────────────────────────

SITUACOES_CONTRATADO = {
    "Contratado pela Decision",
    "Contratado como Hunting",
    "Proposta Aceita",
    "Documentação CLT",
    "Documentação PJ",
    "Documentação Cooperado",
}

SITUACOES_AVANCADO = {
    "Aprovado",
    "Encaminhar Proposta",
    "Entrevista com Cliente",
    "Entrevista Técnica",
    "Encaminhado ao Requisitante",
    "Em avaliação pelo RH",
}

SITUACOES_RECUSADO = {
    "Não Aprovado pelo Cliente",
    "Não Aprovado pelo RH",
    "Não Aprovado pelo Requisitante",
    "Recusado",
    "Desistiu",
    "Desistiu da Contratação",
    "Sem interesse nesta vaga",
}


def get_prospects_da_vaga(codigo_vaga: str, prospects: Dict) -> List[Dict]:
    """Retorna lista de prospects de uma vaga com campo 'status_class' adicionado."""
    vaga_prospects = prospects.get(str(codigo_vaga), {})
    lista = vaga_prospects.get("prospects", [])

    resultado = []
    for p in lista:
        situacao = p.get("situacao_candidado", "")
        if situacao in SITUACOES_CONTRATADO:
            status_class = "contratado"
        elif situacao in SITUACOES_AVANCADO:
            status_class = "avancado"
        elif situacao in SITUACOES_RECUSADO:
            status_class = "recusado"
        else:
            status_class = "neutro"
        resultado.append({**p, "status_class": status_class})

    ordem = {"contratado": 0, "avancado": 1, "neutro": 2, "recusado": 3}
    resultado.sort(key=lambda x: ordem.get(x["status_class"], 2))
    return resultado


def get_codigos_contratados(codigo_vaga: str, prospects: Dict) -> List[str]:
    """Retorna lista de códigos de candidatos contratados para uma vaga."""
    return [p["codigo"] for p in get_prospects_da_vaga(codigo_vaga, prospects)
            if p["status_class"] == "contratado"]


def get_applicants_da_vaga(codigo_vaga: str, prospects: Dict, applicants: Dict) -> List[Dict]:
    """
    Retorna lista unificada de candidatos cruzando prospects + applicants.
    Inclui dados completos do candidato + situação no processo seletivo.
    """
    lista_prospects = get_prospects_da_vaga(codigo_vaga, prospects)
    resultado = []

    for prospect in lista_prospects:
        codigo_candidato = str(prospect.get("codigo", ""))
        applicant_data = applicants.get(codigo_candidato, {})

        nome = prospect.get("nome", "")
        if not nome and applicant_data:
            nome = applicant_data.get("infos_basicas", {}).get("nome", "N/A")

        entry = {
            "codigo": codigo_candidato,
            "nome": nome,
            "situacao": prospect.get("situacao_candidado", ""),
            "status_class": prospect.get("status_class", "neutro"),
            "data_candidatura": prospect.get("data_candidatura", ""),
            "ultima_atualizacao": prospect.get("ultima_atualizacao", ""),
            "comentario": prospect.get("comentario", ""),
            "recrutador": prospect.get("recrutador", ""),
            "applicant_data": applicant_data,
        }
        resultado.append(entry)

    return resultado


# ─── Helpers de applicants ────────────────────────────────────────────────────

def format_applicant_for_prompt(applicant_entry: Dict) -> str:
    """
    Formata os dados de um candidato para o prompt da IA.
    Aceita tanto o dict unificado (de get_applicants_da_vaga) quanto estrutura legada.
    """
    # Formato unificado (vindo de get_applicants_da_vaga)
    if "applicant_data" in applicant_entry:
        codigo = applicant_entry.get("codigo", "")
        nome = applicant_entry.get("nome", "N/A")
        situacao = applicant_entry.get("situacao", "")
        data = applicant_entry.get("applicant_data", {})

        if not data:
            return f"CANDIDATO: {nome} (Código: {codigo})\nSituação no processo: {situacao}\n[Dados completos não disponíveis no applicants.json]"

        info = data.get("infos_basicas", {})
        profissionais = data.get("informacoes_profissionais", {})
        formacao_raw = data.get("formacao", {})
        cv_raw = data.get("cv", {})

        email = info.get("email", "")
        objetivo = info.get("objetivo_profissional", "")
        area_atuacao = profissionais.get("area_atuacao", "")
        nivel_ingles = profissionais.get("nivel_ingles", profissionais.get("ingles", ""))
        nivel_espanhol = profissionais.get("nivel_espanhol", profissionais.get("espanhol", ""))
        conhecimentos = profissionais.get("conhecimentos_tecnicos", profissionais.get("conhecimentos", ""))
        nivel_academico = profissionais.get("nivel_academico", "")

        if isinstance(formacao_raw, list):
            formacao_str = "; ".join([
                f"{f.get('curso','')}/{f.get('instituicao','')}" for f in formacao_raw if f.get('curso')
            ])
        elif isinstance(formacao_raw, dict):
            formacao_str = formacao_raw.get("descricao", "")
        else:
            formacao_str = str(formacao_raw) if formacao_raw else ""

        if isinstance(cv_raw, str):
            cv_str = cv_raw[:3000]
        elif isinstance(cv_raw, dict):
            cv_str = cv_raw.get("texto", cv_raw.get("conteudo", str(cv_raw)))[:3000]
        else:
            cv_str = ""

        return f"""CANDIDATO: {nome} (Código: {codigo})
Email: {email}
Objetivo Profissional: {objetivo}
Área de Atuação: {area_atuacao}
Nível Acadêmico: {nivel_academico}
Inglês: {nivel_ingles} | Espanhol: {nivel_espanhol}
Conhecimentos Técnicos: {conhecimentos}
Formação: {formacao_str}
Situação no processo: {situacao}

CURRÍCULO COMPLETO:
{cv_str}""".strip()

    # Formato legado (applicants.json genérico)
    else:
        habilidades = ", ".join(applicant_entry.get("habilidades", []))
        idiomas = ", ".join(applicant_entry.get("idiomas", []))
        historico_lines = [
            f"  - {h.get('cargo')} @ {h.get('empresa')} ({h.get('periodo')}): {h.get('descricao')}"
            for h in applicant_entry.get("historico", [])
        ]
        historico_str = "\n".join(historico_lines) if historico_lines else "Não informado"

        return f"""CANDIDATO: {applicant_entry.get('nome', 'N/A')} (ID: {applicant_entry.get('id', 'N/A')})
Nível: {applicant_entry.get('nivel', 'N/A')} | Experiência: {applicant_entry.get('experiencia_anos', 0)} anos
Formação: {applicant_entry.get('formacao', 'N/A')}
Habilidades Técnicas: {habilidades}
Idiomas: {idiomas}
Regime: {applicant_entry.get('regime', 'N/A')} | Disponibilidade: {applicant_entry.get('disponibilidade', 'N/A')}
Pretensão Salarial: R$ {applicant_entry.get('pretensao_salarial', 0):,.0f}
Resumo: {applicant_entry.get('resumo', 'N/A')}
Histórico Profissional:
{historico_str}""".strip()
