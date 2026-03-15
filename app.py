import streamlit as st
import json
import os
import time
from pdf_reader import extract_text_from_pdf
from data_loader import load_applicants
from match_engine import analyze_job_description, match_all_applicants, analyze_uploaded_resume

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Decision · Match IA",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Background */
.stApp {
    background: #0a0a0f;
    color: #e8e6f0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0f0f18 !important;
    border-right: 1px solid #1e1e30;
}

[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label {
    color: #9a98b0 !important;
}

/* Header */
.decision-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 2rem 0 1rem;
    border-bottom: 1px solid #1e1e30;
    margin-bottom: 2rem;
}
.decision-logo {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -1px;
    background: linear-gradient(135deg, #7c6af7, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.decision-tag {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 3px;
    color: #7c6af7;
    text-transform: uppercase;
    border: 1px solid #7c6af750;
    padding: 3px 10px;
    border-radius: 20px;
}

/* Cards */
.card {
    background: #12121e;
    border: 1px solid #1e1e30;
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.card:hover {
    border-color: #7c6af750;
}
.card-top {
    background: #12121e;
    border: 1px solid #1e1e30;
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    border-left: 4px solid #7c6af7;
}

/* Rank badge */
.rank-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 1rem;
}
.rank-1 { background: linear-gradient(135deg, #f6c90e, #f09000); color: #000; }
.rank-2 { background: linear-gradient(135deg, #c0c0c0, #888); color: #000; }
.rank-3 { background: linear-gradient(135deg, #cd7f32, #8B4513); color: #fff; }
.rank-other { background: #1e1e30; color: #9a98b0; }

/* Score bar */
.score-wrap { margin: 8px 0; }
.score-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.78rem;
    color: #9a98b0;
    margin-bottom: 4px;
}
.score-bar-bg {
    background: #1e1e30;
    border-radius: 99px;
    height: 6px;
    overflow: hidden;
}
.score-bar-fill {
    height: 100%;
    border-radius: 99px;
    transition: width 0.8s ease;
}

/* Pill tags */
.pill {
    display: inline-block;
    font-size: 0.72rem;
    padding: 3px 10px;
    border-radius: 99px;
    margin: 2px;
    font-weight: 500;
}
.pill-green  { background: #0d2b1a; color: #4ade80; border: 1px solid #166534; }
.pill-red    { background: #2b0d0d; color: #f87171; border: 1px solid #7f1d1d; }
.pill-purple { background: #1a0d2b; color: #c084fc; border: 1px solid #6b21a8; }
.pill-gray   { background: #1e1e30; color: #9a98b0; border: 1px solid #2e2e45; }

/* Recomendação badges */
.rec-alto    { background: #0d2b1a; color: #4ade80; border: 1px solid #166534; padding: 4px 14px; border-radius: 99px; font-size: 0.8rem; font-weight: 600; }
.rec-rec     { background: #0d1f2b; color: #60a5fa; border: 1px solid #1e40af; padding: 4px 14px; border-radius: 99px; font-size: 0.8rem; font-weight: 600; }
.rec-res     { background: #2b1e0d; color: #fbbf24; border: 1px solid #92400e; padding: 4px 14px; border-radius: 99px; font-size: 0.8rem; font-weight: 600; }
.rec-nao     { background: #2b0d0d; color: #f87171; border: 1px solid #7f1d1d; padding: 4px 14px; border-radius: 99px; font-size: 0.8rem; font-weight: 600; }

/* Score total big */
.score-big {
    font-family: 'Syne', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    line-height: 1;
}

/* Section titles */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: #7c6af7;
    margin-bottom: 8px;
}

/* Divider */
.divider { border: none; border-top: 1px solid #1e1e30; margin: 1.5rem 0; }

/* Metric box */
.metric-box {
    background: #12121e;
    border: 1px solid #1e1e30;
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #7c6af7, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.metric-label { font-size: 0.75rem; color: #9a98b0; margin-top: 2px; }

/* Botão primário override */
.stButton > button {
    background: linear-gradient(135deg, #7c6af7, #c084fc) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.6rem 2rem !important;
    width: 100%;
}
.stButton > button:hover {
    opacity: 0.85 !important;
    transform: translateY(-1px);
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0a0a0f; }
::-webkit-scrollbar-thumb { background: #2e2e45; border-radius: 99px; }
</style>
""", unsafe_allow_html=True)


# ─── Helpers ─────────────────────────────────────────────────────────────────

def score_color(score: int) -> str:
    if score >= 75:
        return "#4ade80"
    elif score >= 50:
        return "#fbbf24"
    else:
        return "#f87171"


def rec_badge(rec: str) -> str:
    classes = {
        "Altamente Recomendado": "rec-alto",
        "Recomendado": "rec-rec",
        "Recomendado com Ressalvas": "rec-res",
        "Não Recomendado": "rec-nao",
    }
    cls = classes.get(rec, "rec-nao")
    return f'<span class="{cls}">{rec}</span>'


def rank_badge(rank) -> str:
    if rank == 1:
        return '<span class="rank-badge rank-1">1</span>'
    elif rank == 2:
        return '<span class="rank-badge rank-2">2</span>'
    elif rank == 3:
        return '<span class="rank-badge rank-3">3</span>'
    else:
        return f'<span class="rank-badge rank-other">{rank}</span>'


def render_score_bar(label: str, value: int):
    color = score_color(value)
    st.markdown(f"""
    <div class="score-wrap">
        <div class="score-label"><span>{label}</span><span style="color:{color};font-weight:600">{value}</span></div>
        <div class="score-bar-bg">
            <div class="score-bar-fill" style="width:{value}%;background:{color}"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_pills(items: list, style: str = "pill-purple"):
    html = "".join([f'<span class="pill {style}">{item}</span>' for item in items])
    st.markdown(html, unsafe_allow_html=True)


def render_candidate_card(result: dict, expanded: bool = False):
    rank = result.get("ranking")
    score = result.get("score_total", 0)
    color = score_color(score)

    with st.expander(
        f"{'🥇' if rank == 1 else '🥈' if rank == 2 else '🥉' if rank == 3 else '  '} "
        f"#{rank}  {result.get('nome', 'N/A')}  ·  Score {score}/100",
        expanded=expanded
    ):
        col_score, col_info, col_rec = st.columns([1, 2, 1.5])

        with col_score:
            st.markdown(f"""
            <div style="text-align:center;padding:1rem 0">
                <div class="section-title">Score Geral</div>
                <div class="score-big" style="color:{color}">{score}</div>
                <div style="font-size:0.75rem;color:#9a98b0">de 100</div>
            </div>
            """, unsafe_allow_html=True)
            render_score_bar("Técnico", result.get("score_tecnico", 0))
            render_score_bar("Experiência", result.get("score_experiencia", 0))
            render_score_bar("Idiomas", result.get("score_idiomas", 0))
            render_score_bar("Disponibilidade", result.get("score_disponibilidade", 0))

        with col_info:
            st.markdown(f"""
            <div class="section-title">Perfil</div>
            <div style="font-size:0.85rem;color:#9a98b0;margin-bottom:0.8rem">
                {result.get('nivel','N/A')} · {result.get('experiencia_anos',0)} anos exp.<br>
                📧 {result.get('email','N/A')}<br>
                🗓 {result.get('disponibilidade','N/A')} · {result.get('regime','N/A')}<br>
                💰 R$ {result.get('pretensao_salarial',0):,.0f}
            </div>
            """, unsafe_allow_html=True)

            st.markdown('<div class="section-title">Resumo da Análise</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="font-size:0.85rem;color:#c8c6d8;line-height:1.6">{result.get("resumo_analise","")}</div>', unsafe_allow_html=True)

        with col_rec:
            st.markdown('<div class="section-title">Recomendação</div>', unsafe_allow_html=True)
            st.markdown(rec_badge(result.get("recomendacao", "Não Recomendado")), unsafe_allow_html=True)

            st.markdown('<div class="section-title" style="margin-top:1rem">Habilidades Match</div>', unsafe_allow_html=True)
            render_pills(result.get("habilidades_match", []), "pill-green")

            if result.get("habilidades_faltantes"):
                st.markdown('<div class="section-title" style="margin-top:0.8rem">Lacunas</div>', unsafe_allow_html=True)
                render_pills(result.get("habilidades_faltantes", []), "pill-red")

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        col_forte, col_fraco = st.columns(2)
        with col_forte:
            st.markdown('<div class="section-title">✅ Pontos Fortes</div>', unsafe_allow_html=True)
            for p in result.get("pontos_fortes", []):
                st.markdown(f'<div style="font-size:0.82rem;color:#c8c6d8;padding:4px 0">▸ {p}</div>', unsafe_allow_html=True)
        with col_fraco:
            st.markdown('<div class="section-title">⚠️ Pontos de Atenção</div>', unsafe_allow_html=True)
            for p in result.get("pontos_fracos", []):
                st.markdown(f'<div style="font-size:0.82rem;color:#c8c6d8;padding:4px 0">▸ {p}</div>', unsafe_allow_html=True)


# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="decision-header">
    <div class="decision-logo">DECISION</div>
    <div class="decision-tag">Match IA · Recrutamento</div>
</div>
""", unsafe_allow_html=True)


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div style="font-family:Syne;font-size:1rem;font-weight:700;color:#e8e6f0;margin-bottom:1rem">⚙️ Configuração</div>', unsafe_allow_html=True)

    st.markdown("**Fonte da Vaga**")
    job_source = st.radio(
        "Como deseja inserir a vaga?",
        ["📄 Upload de PDF", "✏️ Texto Manual"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("**Base de Candidatos**")
    db_path = st.text_input("Caminho do JSON", value="applicants.json", label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**Candidato Avulso (opcional)**")
    uploaded_resume = st.file_uploader(
        "Currículo em PDF",
        type=["pdf"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.72rem;color:#555;line-height:1.6">
    Powered by Claude Sonnet<br>
    POSTECH · Datathon Fase 5<br>
    Data Analytics
    </div>
    """, unsafe_allow_html=True)


# ─── Main Content ─────────────────────────────────────────────────────────────
tab_vaga, tab_ranking, tab_avulso = st.tabs(["🎯 Configurar Vaga", "📊 Ranking & Análise", "👤 Candidato Avulso"])

# ── Tab 1: Configurar Vaga ────────────────────────────────────────────────────
with tab_vaga:
    st.markdown('<div style="font-family:Syne;font-size:1.3rem;font-weight:700;margin-bottom:1rem">Descrição da Vaga</div>', unsafe_allow_html=True)

    job_text = ""

    if job_source == "📄 Upload de PDF":
        uploaded_job = st.file_uploader("Faça upload do PDF da vaga", type=["pdf"])
        if uploaded_job:
            with st.spinner("Extraindo texto do PDF..."):
                job_text = extract_text_from_pdf(uploaded_job)
            st.success(f"✅ PDF carregado — {len(job_text)} caracteres extraídos")
            with st.expander("Ver texto extraído"):
                st.text(job_text[:2000])
    else:
        job_text = st.text_area(
            "Cole ou escreva a descrição da vaga:",
            height=300,
            placeholder="Ex: Buscamos um Desenvolvedor Python Sênior para...",
        )

    if job_text:
        st.session_state["job_text"] = job_text

    st.markdown("---")

    col_btn, col_info = st.columns([1, 2])
    with col_btn:
        run_match = st.button("🚀 Executar Match IA", use_container_width=True)

    with col_info:
        if "job_parsed" in st.session_state:
            jp = st.session_state["job_parsed"]
            st.markdown(f"""
            <div class="card" style="padding:1rem">
                <div class="section-title">Vaga Identificada</div>
                <div style="font-size:0.9rem;font-weight:600;color:#e8e6f0">{jp.get('titulo_vaga','N/A')}</div>
                <div style="font-size:0.78rem;color:#9a98b0">{jp.get('nivel_experiencia','N/A')} · {jp.get('regime','N/A')}</div>
            </div>
            """, unsafe_allow_html=True)

    if run_match:
        if not job_text.strip():
            st.error("⚠️ Insira a descrição da vaga antes de executar.")
        else:
            # Analisa vaga
            with st.spinner("Analisando a vaga..."):
                job_parsed = analyze_job_description(job_text)
                st.session_state["job_parsed"] = job_parsed
                st.session_state["job_text"] = job_text

            st.markdown(f"""
            <div class="card-top">
                <div class="section-title">Vaga Processada</div>
                <div style="font-size:1rem;font-weight:600;color:#e8e6f0;margin-bottom:0.5rem">{job_parsed.get('titulo_vaga','N/A')}</div>
                <div style="font-size:0.82rem;color:#9a98b0">{job_parsed.get('resumo_vaga','')}</div>
            </div>
            """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<div class="section-title">Habilidades Obrigatórias</div>', unsafe_allow_html=True)
                render_pills(job_parsed.get("habilidades_obrigatorias", []), "pill-purple")
            with col2:
                st.markdown('<div class="section-title">Habilidades Desejáveis</div>', unsafe_allow_html=True)
                render_pills(job_parsed.get("habilidades_desejaveis", []), "pill-gray")

            # Carrega candidatos e faz match
            try:
                applicants = load_applicants(db_path)
            except FileNotFoundError:
                st.error(f"Base de dados '{db_path}' não encontrada.")
                st.stop()

            progress_bar = st.progress(0)
            status_text = st.empty()

            def update_progress(i, total, name):
                pct = int((i / total) * 100)
                progress_bar.progress(pct)
                status_text.markdown(f'<div style="font-size:0.8rem;color:#9a98b0">Analisando candidato {i+1}/{total}: {name}</div>', unsafe_allow_html=True)

            results = match_all_applicants(applicants, job_text, job_parsed, update_progress)
            progress_bar.progress(100)
            status_text.markdown('<div style="font-size:0.8rem;color:#4ade80">✅ Análise concluída!</div>', unsafe_allow_html=True)

            st.session_state["results"] = results
            st.success(f"✅ {len(results)} candidatos analisados. Acesse a aba **📊 Ranking & Análise**.")


# ── Tab 2: Ranking ────────────────────────────────────────────────────────────
with tab_ranking:
    if "results" not in st.session_state:
        st.markdown("""
        <div style="text-align:center;padding:4rem;color:#555">
            <div style="font-size:3rem;margin-bottom:1rem">🎯</div>
            <div style="font-family:Syne;font-size:1.1rem">Configure e execute o Match na aba anterior</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        results = st.session_state["results"]
        job_parsed = st.session_state.get("job_parsed", {})

        # Métricas gerais
        st.markdown('<div style="font-family:Syne;font-size:1.3rem;font-weight:700;margin-bottom:1rem">Visão Geral</div>', unsafe_allow_html=True)

        total = len(results)
        alto = sum(1 for r in results if r.get("recomendacao") == "Altamente Recomendado")
        rec = sum(1 for r in results if r.get("recomendacao") == "Recomendado")
        avg_score = int(sum(r.get("score_total", 0) for r in results) / total) if total else 0

        m1, m2, m3, m4 = st.columns(4)
        for col, val, label in [
            (m1, total, "Total Candidatos"),
            (m2, alto, "Altamente Recom."),
            (m3, rec, "Recomendados"),
            (m4, avg_score, "Score Médio"),
        ]:
            col.markdown(f"""
            <div class="metric-box">
                <div class="metric-value">{val}</div>
                <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # Filtro
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            filter_rec = st.multiselect(
                "Filtrar por recomendação:",
                ["Altamente Recomendado", "Recomendado", "Recomendado com Ressalvas", "Não Recomendado"],
                default=["Altamente Recomendado", "Recomendado", "Recomendado com Ressalvas", "Não Recomendado"]
            )
        with col_f2:
            min_score = st.slider("Score mínimo:", 0, 100, 0)

        filtered = [r for r in results if r.get("recomendacao") in filter_rec and r.get("score_total", 0) >= min_score]

        st.markdown(f'<div style="font-family:Syne;font-size:1.1rem;font-weight:700;margin:1rem 0 0.5rem">Ranking — {len(filtered)} candidatos</div>', unsafe_allow_html=True)

        for i, result in enumerate(filtered):
            render_candidate_card(result, expanded=(i == 0))

        # Export JSON
        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.download_button(
            label="⬇️ Exportar Resultados (JSON)",
            data=json.dumps(filtered, ensure_ascii=False, indent=2),
            file_name="match_results.json",
            mime="application/json"
        )


# ── Tab 3: Candidato Avulso ───────────────────────────────────────────────────
with tab_avulso:
    st.markdown('<div style="font-family:Syne;font-size:1.3rem;font-weight:700;margin-bottom:0.5rem">Analisar Currículo Avulso</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.85rem;color:#9a98b0;margin-bottom:1.5rem">Envie um currículo em PDF pelo menu lateral e analise contra a vaga configurada.</div>', unsafe_allow_html=True)

    if "job_text" not in st.session_state:
        st.warning("⚠️ Configure e processe uma vaga na aba **🎯 Configurar Vaga** primeiro.")
    elif uploaded_resume is None:
        st.info("📎 Faça upload de um currículo em PDF no menu lateral.")
    else:
        if st.button("🔍 Analisar Currículo", use_container_width=False):
            with st.spinner("Extraindo e analisando currículo..."):
                resume_text = extract_text_from_pdf(uploaded_resume)
                result = analyze_uploaded_resume(resume_text, st.session_state["job_text"])
                st.session_state["resume_result"] = result

        if "resume_result" in st.session_state:
            result = st.session_state["resume_result"]
            score = result.get("score_total", 0)
            color = score_color(score)

            st.markdown(f"""
            <div class="card-top">
                <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1rem">
                    <div>
                        <div class="score-big" style="color:{color}">{score}</div>
                        <div style="font-size:0.75rem;color:#9a98b0">Score Geral</div>
                    </div>
                    <div>
                        <div style="font-family:Syne;font-size:1.1rem;font-weight:700">{result.get('nome','N/A')}</div>
                        <div style="font-size:0.82rem;color:#9a98b0">{result.get('nivel','N/A')} · {result.get('experiencia_anos',0)} anos</div>
                        <div style="margin-top:6px">{rec_badge(result.get('recomendacao','Não Recomendado'))}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                render_score_bar("Técnico", result.get("score_tecnico", 0))
                render_score_bar("Experiência", result.get("score_experiencia", 0))
                render_score_bar("Idiomas", result.get("score_idiomas", 0))

                st.markdown('<div class="section-title" style="margin-top:1rem">Análise</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="font-size:0.84rem;color:#c8c6d8;line-height:1.7">{result.get("resumo_analise","")}</div>', unsafe_allow_html=True)

            with col_b:
                st.markdown('<div class="section-title">✅ Habilidades Match</div>', unsafe_allow_html=True)
                render_pills(result.get("habilidades_match", []), "pill-green")

                if result.get("habilidades_faltantes"):
                    st.markdown('<div class="section-title" style="margin-top:0.8rem">❌ Lacunas</div>', unsafe_allow_html=True)
                    render_pills(result.get("habilidades_faltantes", []), "pill-red")

                st.markdown('<div class="section-title" style="margin-top:0.8rem">✅ Pontos Fortes</div>', unsafe_allow_html=True)
                for p in result.get("pontos_fortes", []):
                    st.markdown(f'<div style="font-size:0.82rem;color:#c8c6d8;padding:3px 0">▸ {p}</div>', unsafe_allow_html=True)

                st.markdown('<div class="section-title" style="margin-top:0.8rem">⚠️ Pontos de Atenção</div>', unsafe_allow_html=True)
                for p in result.get("pontos_fracos", []):
                    st.markdown(f'<div style="font-size:0.82rem;color:#c8c6d8;padding:3px 0">▸ {p}</div>', unsafe_allow_html=True)
