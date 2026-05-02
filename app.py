import streamlit as st
import pandas as pd
import numpy as np
from io import BytesIO
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas

# ══════════════════════════════════════════════
#  CONFIG PAGE
# ══════════════════════════════════════════════
st.set_page_config(
    page_title="Gestionnaire d'Évaluation 3.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════
#  STYLE CSS
# ══════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&display=swap');

/* Header principal */
.main-header {
    background: linear-gradient(135deg, #1a4731 0%, #0f2e1f 100%);
    color: #faf6ee;
    padding: 18px 28px 14px;
    border-radius: 12px;
    border-bottom: 4px solid #c9972c;
    margin-bottom: 24px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}
.main-header h1 {
    font-size: 26px;
    font-weight: 900;
    color: #e8b84b;
    margin: 0;
    letter-spacing: 1px;
}
.main-header p {
    font-size: 11px;
    color: #d4c9b0;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin: 4px 0 0;
}

/* Section titre */
.section-title {
    background: linear-gradient(90deg, #1a4731, #2d6a4f);
    color: #e8b84b;
    padding: 10px 18px;
    border-radius: 8px 8px 0 0;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 0.5px;
    margin-bottom: 0;
}

/* Stat boxes */
.stat-box {
    background: linear-gradient(135deg, #1a4731, #2d6a4f);
    border-radius: 10px;
    padding: 16px;
    text-align: center;
    color: white;
}
.stat-box .val { font-size: 28px; font-weight: 900; color: #e8b84b; }
.stat-box .lbl { font-size: 10px; letter-spacing: 2px; text-transform: uppercase; color: #d4c9b0; }
.stat-box .sub { font-size: 11px; color: rgba(255,255,255,0.7); margin-top: 3px; }

/* Badge étape */
.etape-badge {
    background: #c9972c;
    color: #1a4731;
    padding: 4px 14px;
    border-radius: 16px;
    font-weight: 700;
    font-size: 13px;
    display: inline-block;
}

/* Analyse */
.analyse-box {
    background: #f5f0e8;
    border-left: 4px solid #c9972c;
    border-radius: 0 8px 8px 0;
    padding: 16px 20px;
    margin-bottom: 14px;
    font-size: 14px;
    line-height: 1.8;
}
.analyse-box h4 {
    color: #1a4731;
    font-weight: 700;
    margin-bottom: 8px;
    font-size: 14px;
}

/* Signature */
.signature-row {
    display: flex;
    justify-content: space-between;
    margin-top: 30px;
    padding-top: 20px;
    border-top: 2px solid #d4c9b0;
}
.sig-block { text-align: center; }
.sig-role { font-size: 11px; text-transform: uppercase; letter-spacing: 1.5px; color: #1a4731; font-weight: 600; }
.sig-line { border-top: 1.5px solid #333; margin: 24px auto 6px; width: 120px; }
.sig-name { font-weight: 700; font-size: 15px; }

/* Footer */
.footer {
    text-align: center;
    padding: 14px;
    font-size: 11px;
    color: #aaa;
    letter-spacing: 1px;
    border-top: 1px solid #e0d9c8;
    margin-top: 32px;
}

/* Table styling */
.stDataFrame { border-radius: 8px; overflow: hidden; }

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1a4731, #2d6a4f);
    padding: 14px 16px;
    border-radius: 10px;
    color: white;
}
div[data-testid="stMetric"] label { color: #d4c9b0 !important; }
div[data-testid="stMetric"] div { color: #e8b84b !important; font-size: 24px !important; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════
#  CONSTANTES
# ══════════════════════════════════════════════
MATIERES = ['Lecture', 'E.E', 'ES', 'EST', 'Maths', 'Dictée', 'EA/Vivant', 'EA/Plastique', 'EPS']
NB_MAT = len(MATIERES)
VERT = colors.HexColor('#1a4731')
OR = colors.HexColor('#c9972c')
CREME = colors.HexColor('#faf6ee')
GRIS = colors.HexColor('#d4c9b0')

# ══════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════
st.markdown("""
<div class="main-header">
  <h1>📊 Gestionnaire d'Évaluation 3.0</h1>
  <p>by Maître Mariano · Outil pédagogique numérique</p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════
#  SIDEBAR — INFORMATIONS INSTITUTIONNELLES
# ══════════════════════════════════════════════
with st.sidebar:
    st.markdown("### 🏫 Informations institutionnelles")
    ddemp     = st.text_input("DDEMP", placeholder="ex: Atlantique-Littoral")
    cs        = st.text_input("CS (Circonscription Scolaire)", placeholder="ex: CS de Calavi")
    epp       = st.text_input("EPP", placeholder="ex: EPP Calavi-Centre")
    cours     = st.selectbox("Cours", ["", "CI", "CP", "CE1", "CE2", "CM1", "CM2"])
    etape     = st.selectbox("Étape", ["", "1", "2", "3"])
    annee     = st.text_input("Année scolaire", placeholder="2024-2025")
    admin     = st.text_input("L'Administrateur", placeholder="Prénom NOM")
    directeur = st.text_input("Le Directeur", placeholder="Prénom NOM")

    st.divider()
    st.markdown("### ⚙️ Configuration")
    nb_eleves = st.number_input("Nombre d'élèves inscrits", min_value=1, max_value=100, value=71)
    seuil     = st.number_input("Seuil de réussite (/20)", min_value=0.0, max_value=20.0, value=10.0, step=0.5)

    if etape:
        st.markdown(f'<div class="etape-badge">ÉTAPE {etape}</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════
#  INITIALISATION SESSION STATE
# ══════════════════════════════════════════════
if 'df' not in st.session_state or len(st.session_state.df) != nb_eleves:
    st.session_state.df = pd.DataFrame({
        'Nom et prénoms': [''] * nb_eleves,
        'Sexe': [''] * nb_eleves,
        **{m: [None] * nb_eleves for m in MATIERES}
    })

# ══════════════════════════════════════════════
#  ONGLETS
# ══════════════════════════════════════════════
tab1, tab2, tab3 = st.tabs(["① Saisie des notes", "② Statistiques", "③ Analyse & Rapport"])

# ══════════════════════════════════════════════
#  TAB 1 — SAISIE
# ══════════════════════════════════════════════
with tab1:
    st.markdown("#### 📝 Tableau de saisie des notes")
    st.caption("Saisissez les notes (0–20). Les calculs sont automatiques.")

    # Config colonnes éditables
    col_config = {
        'Nom et prénoms': st.column_config.TextColumn("Nom et prénoms", width="large"),
        'Sexe': st.column_config.SelectboxColumn("Sexe", options=["", "G", "F"], width="small"),
    }
    for m in MATIERES:
        col_config[m] = st.column_config.NumberColumn(
            m, min_value=0.0, max_value=20.0, step=0.25, format="%.2f", width="small"
        )

    edited_df = st.data_editor(
        st.session_state.df,
        column_config=col_config,
        use_container_width=True,
        hide_index=False,
        num_rows="fixed",
        key="data_editor"
    )
    st.session_state.df = edited_df

    # ── Calculs automatiques ──
    df = edited_df.copy()
    notes_cols = MATIERES

    df['Total']    = df[notes_cols].apply(pd.to_numeric, errors='coerce').sum(axis=1)
    df['Moyenne']  = df[notes_cols].apply(pd.to_numeric, errors='coerce').mean(axis=1).round(2)
    df['Mat.≥seuil'] = df[notes_cols].apply(
        lambda row: (pd.to_numeric(row, errors='coerce') >= seuil).sum(), axis=1
    )
    df['Seuil']    = df['Moyenne'].apply(lambda m: 'OUI' if pd.notna(m) and m >= seuil else 'NON')

    # Rang (dense)
    df['_moy_sort'] = pd.to_numeric(df['Moyenne'], errors='coerce')
    df['Rang'] = df['_moy_sort'].rank(method='min', ascending=False).astype('Int64')
    df.loc[df['_moy_sort'].isna(), 'Rang'] = pd.NA

    st.divider()
    st.markdown("#### 📊 Résultats calculés")
    result_df = df[['Nom et prénoms', 'Sexe', 'Total', 'Moyenne', 'Mat.≥seuil', 'Seuil', 'Rang']].copy()
    result_df.index = range(1, len(result_df) + 1)

    def color_seuil(val):
        if val == 'OUI': return 'color: #2d6a4f; font-weight: bold'
        if val == 'NON': return 'color: #c0392b; font-weight: bold'
        return ''

    def color_moy(val):
        try:
            v = float(val)
            if v >= 15: return 'color: #2d6a4f; font-weight: bold'
            if v >= seuil: return 'color: #c9972c'
            return 'color: #c0392b'
        except: return ''

    styled = result_df.style.applymap(color_seuil, subset=['Seuil']).applymap(color_moy, subset=['Moyenne'])
    st.dataframe(styled, use_container_width=True)

# ══════════════════════════════════════════════
#  CALCUL STATISTIQUES (partagé)
# ══════════════════════════════════════════════
def compute_stats(df, seuil):
    notes_num = df[MATIERES].apply(pd.to_numeric, errors='coerce')
    df = df.copy()
    df['_moy'] = notes_num.mean(axis=1)
    df['_has'] = notes_num.notna().any(axis=1)

    inscrits    = len(df)
    composants  = df['_has'].sum()
    absents     = inscrits - composants
    df_comp     = df[df['_has']]

    admis_total = (df_comp['_moy'] >= seuil).sum()
    df_g        = df_comp[df_comp['Sexe'] == 'G']
    df_f        = df_comp[df_comp['Sexe'] == 'F']
    nb_g        = len(df_g)
    nb_f        = len(df_f)
    admis_g     = (df_g['_moy'] >= seuil).sum() if nb_g else 0
    admis_f     = (df_f['_moy'] >= seuil).sum() if nb_f else 0

    moy_class = df_comp['_moy'].mean() if composants else 0
    moy_g     = df_g['_moy'].mean() if nb_g else 0
    moy_f     = df_f['_moy'].mean() if nb_f else 0

    moys = df_comp['_moy'].dropna()
    r15     = (moys >= 15).sum()
    r12     = ((moys >= 12) & (moys < 15)).sum()
    r10     = ((moys >= 10) & (moys < 12)).sum()
    r_inf10 = (moys < 10).sum()
    r_inf8  = (moys < 8).sum()

    pct_reussite   = admis_total / composants * 100 if composants else 0
    pct_echec      = (composants - admis_total) / composants * 100 if composants else 0
    pct_reussite_g = admis_g / nb_g * 100 if nb_g else 0
    pct_reussite_f = admis_f / nb_f * 100 if nb_f else 0
    pct_echec_g    = (nb_g - admis_g) / nb_g * 100 if nb_g else 0
    pct_echec_f    = (nb_f - admis_f) / nb_f * 100 if nb_f else 0

    # Matières force/faible
    mat_avg = {}
    for m in MATIERES:
        col = pd.to_numeric(df_comp[m], errors='coerce').dropna()
        mat_avg[m] = col.mean() if len(col) else 0

    mf_ens = max(mat_avg, key=mat_avg.get) if mat_avg else '—'
    mw_ens = min(mat_avg, key=mat_avg.get) if mat_avg else '—'

    mat_avg_g, mat_avg_f = {}, {}
    for m in MATIERES:
        cg = pd.to_numeric(df_g[m], errors='coerce').dropna()
        cf = pd.to_numeric(df_f[m], errors='coerce').dropna()
        mat_avg_g[m] = cg.mean() if len(cg) else 0
        mat_avg_f[m] = cf.mean() if len(cf) else 0

    mf_g = max(mat_avg_g, key=mat_avg_g.get) if nb_g else '—'
    mw_g = min(mat_avg_g, key=mat_avg_g.get) if nb_g else '—'
    mf_f = max(mat_avg_f, key=mat_avg_f.get) if nb_f else '—'
    mw_f = min(mat_avg_f, key=mat_avg_f.get) if nb_f else '—'

    # Réussite par matière
    mat_stats = []
    for m in MATIERES:
        col_all = pd.to_numeric(df_comp[m], errors='coerce').dropna()
        col_g   = pd.to_numeric(df_g[m],    errors='coerce').dropna()
        col_f   = pd.to_numeric(df_f[m],    errors='coerce').dropna()
        admis_m_all = (col_all >= seuil).sum()
        admis_m_g   = (col_g   >= seuil).sum()
        admis_m_f   = (col_f   >= seuil).sum()
        mat_stats.append({
            'Matière': m,
            'G ≥ seuil': admis_m_g, 'F ≥ seuil': admis_m_f, 'Total': admis_m_all,
            '% G': f"{admis_m_g/len(col_g)*100:.2f}%" if len(col_g) else '—',
            '% F': f"{admis_m_f/len(col_f)*100:.2f}%" if len(col_f) else '—',
            '% T': f"{admis_m_all/len(col_all)*100:.2f}%" if len(col_all) else '—',
        })

    return dict(
        inscrits=inscrits, composants=int(composants), absents=int(absents),
        admis_total=int(admis_total), admis_g=int(admis_g), admis_f=int(admis_f),
        nb_g=int(nb_g), nb_f=int(nb_f),
        moy_class=moy_class, moy_g=moy_g, moy_f=moy_f,
        r15=int(r15), r12=int(r12), r10=int(r10), r_inf10=int(r_inf10), r_inf8=int(r_inf8),
        pct_reussite=pct_reussite, pct_echec=pct_echec,
        pct_reussite_g=pct_reussite_g, pct_reussite_f=pct_reussite_f,
        pct_echec_g=pct_echec_g, pct_echec_f=pct_echec_f,
        mf_ens=mf_ens, mw_ens=mw_ens, mf_g=mf_g, mw_g=mw_g, mf_f=mf_f, mw_f=mw_f,
        mat_stats=mat_stats,
    )

s = compute_stats(st.session_state.df, seuil)

# ══════════════════════════════════════════════
#  TAB 2 — STATISTIQUES
# ══════════════════════════════════════════════
with tab2:
    st.markdown("#### 📈 Données quantitatives")

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric("Inscrits", s['inscrits'])
    col2.metric("Composants", s['composants'],
                f"{s['composants']/s['inscrits']*100:.1f}%" if s['inscrits'] else "—")
    col3.metric("Absents", s['absents'])
    col4.metric("Taux de réussite", f"{s['pct_reussite']:.2f}%",
                f"G:{s['pct_reussite_g']:.1f}% | F:{s['pct_reussite_f']:.1f}%")
    col5.metric("Taux d'échec", f"{s['pct_echec']:.2f}%",
                f"G:{s['pct_echec_g']:.1f}% | F:{s['pct_echec_f']:.1f}%")
    col6.metric("Moy. classe", f"{s['moy_class']:.2f}/20",
                f"G:{s['moy_g']:.2f} | F:{s['moy_f']:.2f}")

    st.divider()
    st.markdown("#### 📊 Répartition par tranches")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("≥ 15/20", s['r15'])
    c2.metric("12 – 14", s['r12'])
    c3.metric("10 – 11", s['r10'])
    c4.metric("< 10", s['r_inf10'])
    c5.metric("< 8 (gr. diff.)", s['r_inf8'])

    # Graphique répartition
    chart_data = pd.DataFrame({
        'Tranche': ['≥15', '12-14', '10-11', '<10', '<8'],
        'Élèves': [s['r15'], s['r12'], s['r10'], s['r_inf10'], s['r_inf8']]
    }).set_index('Tranche')
    st.bar_chart(chart_data, color="#2d6a4f")

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Matière forte / faible**")
        st.markdown(f"""
| | Mat. forte | Mat. faible |
|---|---|---|
| **Ensemble** | {s['mf_ens']} | {s['mw_ens']} |
| **Garçons** | {s['mf_g']} | {s['mw_g']} |
| **Filles** | {s['mf_f']} | {s['mw_f']} |
""")
        st.markdown(f"**Écart G–F :** `{abs(s['moy_g'] - s['moy_f']):.2f} pts`")

    with col_b:
        st.markdown("**Participation & Réussite**")
        part_data = {
            'Catégorie': ['Inscrits', 'Ont composé', 'N\'ont pas composé', 'Ont atteint le seuil', 'N\'ont pas atteint'],
            'G':     [s['nb_g'], s['nb_g'], 0, s['admis_g'], s['nb_g']-s['admis_g']],
            'F':     [s['nb_f'], s['nb_f'], 0, s['admis_f'], s['nb_f']-s['admis_f']],
            'Total': [s['inscrits'], s['composants'], s['absents'], s['admis_total'], s['composants']-s['admis_total']],
        }
        st.dataframe(pd.DataFrame(part_data), hide_index=True, use_container_width=True)

    st.divider()
    st.markdown("#### 📋 Réussite par matière")
    mat_df = pd.DataFrame(s['mat_stats'])
    st.dataframe(mat_df, hide_index=True, use_container_width=True)

# ══════════════════════════════════════════════
#  GÉNÉRATION ANALYSE PSYCHOPÉDAGOGIQUE
# ══════════════════════════════════════════════
def generate_analyse(s, cours, etape, seuil):
    pct = s['pct_reussite']
    cours_txt = cours or 'la classe'
    etape_txt = etape or '—'

    if pct >= 80:
        psycho = (
            f"La classe de {cours_txt} présente un profil de maîtrise très satisfaisant (Étape {etape_txt}). "
            f"Le taux de réussite global ({pct:.2f}%) reflète une mobilisation efficace des ressources cognitives "
            f"et une solide structuration des savoirs (assimilation-accommodation, Piaget). "
            f"La matière forte — **{s['mf_ens']}** — témoigne d'un réel potentiel intellectuel mobilisé. "
            f"L'écart G-F de {abs(s['moy_g']-s['moy_f']):.2f} pts "
            + ("indique un environnement pédagogique équitable. " if abs(s['moy_g']-s['moy_f']) < 1 else "appelle une vigilance sur les inégalités de genre. ")
            + f"Les {s['r15']} élèves à ≥ 15/20 constituent le noyau d'excellence de la classe."
        )
        recomms = [
            f"**Enrichissement cognitif :** proposer des situations-problèmes complexes stimulant la pensée divergente.",
            f"**Contrat de réussite :** valoriser les acquis pour renforcer la motivation intrinsèque.",
            f"**Différenciation ascendante :** défis cognitifs adaptés aux {s['r15']} élèves à fort potentiel.",
            f"**Remédiation en {s['mw_ens']} :** vigilance maintenue sur la matière la moins maîtrisée.",
            f"**Équité de genre :** consolider l'environnement pédagogique pour tous.",
        ]
    elif pct >= 50:
        psycho = (
            f"Le taux de réussite de {pct:.2f}% (Étape {etape_txt}) traduit des acquisitions globalement satisfaisantes "
            f"mais hétérogènes en {cours_txt}. En **{s['mf_ens']}**, les élèves mobilisent efficacement leurs schèmes "
            f"assimilateurs (Piaget). En **{s['mw_ens']}**, des obstacles épistémiques persistent. "
            f"L'écart genré (G : {s['moy_g']:.2f}/20 | F : {s['moy_f']:.2f}/20) révèle des facteurs socio-affectifs "
            f"différenciés. Le taux d'échec ({s['pct_echec']:.2f}%) et les {s['r_inf8']} élèves en grande difficulté "
            f"appellent un étayage pédagogique ciblé (Bruner)."
        )
        recomms = [
            f"**Évaluation formative continue :** réguler les apprentissages par des rétroactions correctives.",
            f"**Groupes de besoins différenciés** selon les profils d'apprentissage identifiés.",
            f"**Didactique de l'erreur en {s['mw_ens']} :** reconstruire les représentations erronées.",
            f"**Tutorat par les pairs :** activer la ZPD (Vygotski) en {s['mw_ens']}.",
            f"**Remédiation genrée :** {s['nb_g']-s['admis_g']} garçons et {s['nb_f']-s['admis_f']} filles n'ont pas atteint le seuil.",
        ]
    else:
        psycho = (
            f"Le taux de réussite de {pct:.2f}% révèle des lacunes significatives ({cours_txt}, Étape {etape_txt}). "
            f"Les performances genrées (G : {s['moy_g']:.2f}/20 | F : {s['moy_f']:.2f}/20) suggèrent des obstacles "
            f"socio-affectifs différenciés. Les {s['r_inf8']} élèves en grande difficulté (<8/20) témoignent d'une zone "
            f"proximale de développement (Vygotski) insuffisamment activée. Le taux d'échec de {s['pct_echec']:.2f}% "
            f"constitue un signal d'alarme pédagogique nécessitant une remédiation urgente."
        )
        recomms = [
            f"**Diagnostic des prérequis :** cartographier les lacunes structurelles par évaluation ciblée.",
            f"**Médiation cognitive (Feuerstein) :** modifier la capacité d'apprentissage par interaction médiatisée.",
            f"**Pédagogie par objectifs (Bloom) :** décomposer les apprentissages en objectifs opérationnels.",
            f"**Contrats pédagogiques individualisés** pour les {s['r_inf8']} élèves en grande difficulté (<8/20).",
            f"**Remédiation urgente en {s['mw_ens']} :** G({s['nb_g']-s['admis_g']}) et F({s['nb_f']-s['admis_f']}) par groupes homogènes.",
            f"**Encadrement renforcé** et implication parentale dans le suivi des apprentissages.",
        ]
    return psycho, recomms

# ══════════════════════════════════════════════
#  TAB 3 — ANALYSE & RAPPORT
# ══════════════════════════════════════════════
with tab3:
    psycho, recomms = generate_analyse(s, cours, etape, seuil)

    st.markdown("#### 🧠 Analyse psychopédagogique & Recommandations")

    # Profil
    with st.container():
        st.markdown("""<div class="analyse-box">
<h4>I. PROFIL DE LA CLASSE</h4>""", unsafe_allow_html=True)
        st.markdown(
            f"**Inscrits :** {s['inscrits']} &nbsp;|&nbsp; "
            f"**Composants :** {s['composants']} &nbsp;|&nbsp; "
            f"**Absents :** {s['absents']}  \n"
            f"**Admis :** {s['admis_total']}/{s['composants']} &nbsp;|&nbsp; "
            f"**Taux :** {s['pct_reussite']:.2f}%  \n"
            f"**Moy. classe :** {s['moy_class']:.2f}/20 &nbsp; G:{s['moy_g']:.2f} F:{s['moy_f']:.2f}  \n"
            f"**≥15:** {s['r15']} | **12-14:** {s['r12']} | **10-11:** {s['r10']} | **<10:** {s['r_inf10']}  \n"
            f"**Mat. forte :** {s['mf_ens']} &nbsp;|&nbsp; **Mat. faible :** {s['mw_ens']}"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()

    # Psycho
    st.markdown('<div class="analyse-box"><h4>II. ANALYSE PSYCHOPÉDAGOGIQUE</h4></div>', unsafe_allow_html=True)
    st.markdown(psycho)

    st.divider()

    # Recommandations
    st.markdown("**III. RECOMMANDATIONS PÉDAGOGIQUES**")
    for r in recomms:
        st.markdown(f"▶ {r}")

    st.divider()

    # Signatures
    col_s1, col_s2, col_s3 = st.columns([2, 1, 2])
    with col_s1:
        st.markdown(f"""
<div style="text-align:center;">
  <div style="font-size:11px;text-transform:uppercase;letter-spacing:1.5px;color:#1a4731;font-weight:600;">L'Administrateur</div>
  <div style="border-top:1.5px solid #333;margin:28px auto 8px;width:130px;"></div>
  <div style="font-weight:700;font-size:15px;">{admin or '—'}</div>
</div>""", unsafe_allow_html=True)
    with col_s2:
        st.markdown('<div style="text-align:center;color:#c9972c;font-size:13px;font-weight:700;padding-top:20px;">✦ By MAÎTRE MARIANO 3.0 ✦</div>', unsafe_allow_html=True)
    with col_s3:
        st.markdown(f"""
<div style="text-align:center;">
  <div style="font-size:11px;text-transform:uppercase;letter-spacing:1.5px;color:#1a4731;font-weight:600;">Le Directeur</div>
  <div style="border-top:1.5px solid #333;margin:28px auto 8px;width:130px;"></div>
  <div style="font-weight:700;font-size:15px;">{directeur or '—'}</div>
</div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════
#  EXPORT PDF (ReportLab)
# ══════════════════════════════════════════════
def build_pdf(df, s, seuil, ddemp, cs, epp, cours, etape, annee, admin, directeur, psycho, recomms):
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(A4),
        leftMargin=15*mm, rightMargin=15*mm,
        topMargin=15*mm, bottomMargin=15*mm
    )
    W, H = landscape(A4)
    styles = getSampleStyleSheet()

    VERT_RGB = colors.HexColor('#1a4731')
    OR_RGB   = colors.HexColor('#c9972c')
    CREME_RGB = colors.HexColor('#faf6ee')
    GRIS_RGB = colors.HexColor('#d4c9b0')

    style_titre = ParagraphStyle('titre', fontName='Helvetica-Bold', fontSize=14,
                                  textColor=OR_RGB, alignment=TA_CENTER, spaceAfter=4)
    style_sous  = ParagraphStyle('sous', fontName='Helvetica', fontSize=8,
                                  textColor=colors.white, alignment=TA_CENTER, spaceAfter=8)
    style_body  = ParagraphStyle('body', fontName='Helvetica', fontSize=9,
                                  leading=14, spaceAfter=6)
    style_h2    = ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=11,
                                  textColor=VERT_RGB, spaceAfter=6, spaceBefore=10)
    style_recomm = ParagraphStyle('recomm', fontName='Helvetica', fontSize=9,
                                   leading=14, leftIndent=14, spaceAfter=5)

    story = []

    # ── En-tête PAGE 1 ──
    header_data = [[
        Paragraph(f"<font color='#c9972c'><b>MON GESTIONNAIRE D'ÉVALUATION 3.0</b></font>", style_titre),
    ]]
    header_table = Table(header_data, colWidths=[W - 30*mm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), VERT_RGB),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LINEBELOW', (0,0), (-1,-1), 2, OR_RGB),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 4*mm))

    # Infos institutionnelles
    info_data = [
        [f"DDEMP : {ddemp or '—'}", f"EPP : {epp or '—'}", f"Étape : {etape or '—'}"],
        [f"CS : {cs or '—'}", f"Cours : {cours or '—'}", f"Année : {annee or '—'}"],
    ]
    info_table = Table(info_data, colWidths=[(W-30*mm)/3]*3)
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor('#1c1a14')),
        ('BACKGROUND', (0,0), (-1,-1), CREME_RGB),
        ('BOX', (0,0), (-1,-1), 0.5, GRIS_RGB),
        ('GRID', (0,0), (-1,-1), 0.3, GRIS_RGB),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 5*mm))

    # ── Tableau des élèves ──
    story.append(Paragraph("▶ TABLEAU DES RÉSULTATS", style_h2))

    notes_num = df[MATIERES].apply(pd.to_numeric, errors='coerce')
    moyennes  = notes_num.mean(axis=1)
    rangs = moyennes.rank(method='min', ascending=False).fillna(0).astype(int)

    header_row = ['N°', 'Nom et prénoms', 'Sx'] + MATIERES + ['Total', 'Moy.', 'Mat≥seuil', 'Seuil', 'Rang']
    table_data = [header_row]

    for i, (_, row) in enumerate(df.iterrows()):
        notes = [pd.to_numeric(row[m], errors='coerce') for m in MATIERES]
        has_notes = any(pd.notna(n) for n in notes)
        total = sum(n for n in notes if pd.notna(n))
        moy   = moyennes.iloc[i]
        mat_sup = sum(1 for n in notes if pd.notna(n) and n >= seuil)
        seuil_txt = 'OUI' if pd.notna(moy) and moy >= seuil else ('NON' if has_notes else '—')
        rang_txt = str(rangs.iloc[i]) if has_notes else '—'

        data_row = (
            [str(i+1), row['Nom et prénoms'] or '', row['Sexe'] or '']
            + [f"{n:.2f}" if pd.notna(n) else '—' for n in notes]
            + [
                f"{total:.2f}" if has_notes else '—',
                f"{moy:.2f}" if pd.notna(moy) else '—',
                f"{mat_sup}/9" if has_notes else '—',
                seuil_txt,
                rang_txt
            ]
        )
        table_data.append(data_row)

    col_widths = [8*mm, 40*mm, 8*mm] + [13*mm]*9 + [14*mm, 14*mm, 16*mm, 12*mm, 10*mm]
    eleve_table = Table(table_data, colWidths=col_widths, repeatRows=1)

    ts = [
        ('BACKGROUND', (0,0), (-1,0), VERT_RGB),
        ('TEXTCOLOR', (0,0), (-1,0), OR_RGB),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 7),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (1,0), (1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.3, GRIS_RGB),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('LEFTPADDING', (1,1), (1,-1), 4),
    ]
    # Alternance couleurs + couleurs OUI/NON
    for i in range(1, len(table_data)):
        if i % 2 == 0:
            ts.append(('BACKGROUND', (0,i), (-1,i), CREME_RGB))
        seuil_val = table_data[i][-2]
        if seuil_val == 'OUI':
            ts.append(('TEXTCOLOR', (-2,i), (-2,i), colors.HexColor('#2d6a4f')))
            ts.append(('FONTNAME',  (-2,i), (-2,i), 'Helvetica-Bold'))
        elif seuil_val == 'NON':
            ts.append(('TEXTCOLOR', (-2,i), (-2,i), colors.HexColor('#c0392b')))
            ts.append(('FONTNAME',  (-2,i), (-2,i), 'Helvetica-Bold'))

    eleve_table.setStyle(TableStyle(ts))
    story.append(eleve_table)

    # ── PAGE 2 : STATISTIQUES ──
    story.append(PageBreak())
    story.append(Paragraph("I. DONNÉES QUANTITATIVES", style_h2))

    stat_lines = [
        f"Inscrits : {s['inscrits']}   |   Composants : {s['composants']} ({s['composants']/s['inscrits']*100:.2f}% si inscrits)   |   Absents : {s['absents']}",
        f"Taux de réussite — Ensemble : {s['pct_reussite']:.2f}%  |  G : {s['pct_reussite_g']:.2f}%  |  F : {s['pct_reussite_f']:.2f}%",
        f"Taux d'échec       — Ensemble : {s['pct_echec']:.2f}%  |  G : {s['pct_echec_g']:.2f}%  |  F : {s['pct_echec_f']:.2f}%",
        f"Moy. classe : {s['moy_class']:.2f}/20  |  G : {s['moy_g']:.2f}  |  F : {s['moy_f']:.2f}   (Écart G-F : {abs(s['moy_g']-s['moy_f']):.2f} pts)",
        f"Répartition : ≥15 ({s['r15']})  12-14 ({s['r12']})  10-11 ({s['r10']})  <10 ({s['r_inf10']})  <8 ({s['r_inf8']})",
        f"Mat. forte ensemble : {s['mf_ens']}  |  Mat. faible ensemble : {s['mw_ens']}",
        f"Mat. forte G : {s['mf_g']}  |  Mat. faible G : {s['mw_g']}",
        f"Mat. forte F : {s['mf_f']}  |  Mat. faible F : {s['mw_f']}",
    ]
    for line in stat_lines:
        story.append(Paragraph(line, style_body))

    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("RÉUSSITE PAR MATIÈRE", style_h2))

    mat_header = ['Matière', 'G ≥ seuil', 'F ≥ seuil', 'Total', '% G', '% F', '% T']
    mat_rows   = [mat_header] + [
        [m['Matière'], m['G ≥ seuil'], m['F ≥ seuil'], m['Total'], m['% G'], m['% F'], m['% T']]
        for m in s['mat_stats']
    ]
    mat_table = Table(mat_rows, colWidths=[35*mm,25*mm,25*mm,25*mm,25*mm,25*mm,25*mm])
    mat_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), VERT_RGB),
        ('TEXTCOLOR', (0,0), (-1,0), OR_RGB),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME', (0,1), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 0.4, GRIS_RGB),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,1), (0,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CREME_RGB]),
    ]))
    story.append(mat_table)

    # ── PAGE 3 : ANALYSE ──
    story.append(PageBreak())
    story.append(Paragraph("II. ANALYSE PSYCHOPÉDAGOGIQUE", style_h2))

    # Nettoyer le markdown pour ReportLab
    psycho_clean = psycho.replace('**', '').replace('*', '')
    story.append(Paragraph(psycho_clean, style_body))

    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("III. RECOMMANDATIONS PÉDAGOGIQUES", style_h2))

    for r in recomms:
        r_clean = r.replace('**', '').replace('*', '')
        story.append(Paragraph(f"▶  {r_clean}", style_recomm))

    # Signatures
    story.append(Spacer(1, 12*mm))
    story.append(HRFlowable(width="100%", thickness=1.5, color=GRIS_RGB))
    story.append(Spacer(1, 6*mm))

    sig_data = [[
        Paragraph(f"L'Administrateur<br/><br/><u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u><br/><b>{admin or '—'}</b>",
                  ParagraphStyle('sig', fontName='Helvetica', fontSize=10, alignment=TA_CENTER)),
        Paragraph("<font color='#c9972c'><b>✦  By MAÎTRE MARIANO 3.0  ✦</b></font>",
                  ParagraphStyle('center', fontName='Helvetica-Bold', fontSize=11, alignment=TA_CENTER)),
        Paragraph(f"Le Directeur<br/><br/><u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u><br/><b>{directeur or '—'}</b>",
                  ParagraphStyle('sig', fontName='Helvetica', fontSize=10, alignment=TA_CENTER)),
    ]]
    sig_table = Table(sig_data, colWidths=[(W-30*mm)/3]*3)
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(sig_table)

    def footer(canvas_obj, doc_obj):
        canvas_obj.saveState()
        canvas_obj.setFillColor(VERT_RGB)
        canvas_obj.rect(0, 0, W, 10*mm, fill=1, stroke=0)
        canvas_obj.setFillColor(OR_RGB)
        canvas_obj.setFont('Helvetica', 7)
        txt = f"✦ GESTIONNAIRE D'ÉVALUATION 3.0 · By MAÎTRE MARIANO · {epp or ''} · {cours or ''} · Étape {etape or ''} · {annee or ''}  —  Page {doc_obj.page}"
        canvas_obj.drawCentredString(W/2, 3.5*mm, txt)
        canvas_obj.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    buf.seek(0)
    return buf

# ══════════════════════════════════════════════
#  BOUTON EXPORT PDF
# ══════════════════════════════════════════════
st.divider()
col_pdf, col_info = st.columns([1, 3])
with col_pdf:
    if st.button("⬇️ Télécharger le rapport PDF", type="primary", use_container_width=True):
        with st.spinner("Génération du PDF en cours..."):
            psycho_pdf, recomms_pdf = generate_analyse(s, cours, etape, seuil)
            pdf_buf = build_pdf(
                st.session_state.df, s, seuil,
                ddemp, cs, epp, cours, etape, annee, admin, directeur,
                psycho_pdf, recomms_pdf
            )
            fname = f"Evaluation_{cours or 'classe'}_Etape{etape or 'X'}_{epp.replace(' ','_') if epp else 'EPP'}.pdf"
            st.download_button(
                label="📄 Cliquer ici pour télécharger",
                data=pdf_buf,
                file_name=fname,
                mime="application/pdf",
                use_container_width=True
            )
with col_info:
    st.info("Le PDF contient 3 pages : **Tableau des élèves** · **Statistiques** · **Analyse psychopédagogique & Recommandations**")

# ══════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════
st.markdown("""
<div class="footer">
  ✦ GESTIONNAIRE D'ÉVALUATION 3.0 · By MAÎTRE MARIANO · Outil pédagogique numérique ✦
</div>
""", unsafe_allow_html=True)
