import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Veltrosia - Tableau de bord et matrice", layout="wide")

def load_csv(uploader, default_path):
    if uploader is not None:
        return pd.read_csv(uploader)
    return pd.read_csv(default_path)

def safe_logo(path_str: str):
    p = Path(path_str)
    return p.exists()

def kpi_cards(latest_df: pd.DataFrame):
    # Streamlit peut afficher "n/a" si la valeur n'est pas un texte propre.
    # On force donc des chaînes explicites et on sécurise les valeurs manquantes.
    cols = st.columns(3)
    for i, r in enumerate(latest_df.itertuples(index=False)):
        with cols[i % 3]:
            label = str(getattr(r, "kpi", "")).strip() or "KPI"

            ref = getattr(r, "reference", "")
            cible = getattr(r, "cible", "")
            unite = getattr(r, "unite", "")

            ref_txt = "" if pd.isna(ref) else str(ref).strip()
            cible_txt = "" if pd.isna(cible) else str(cible).strip()
            unite_txt = "" if pd.isna(unite) else str(unite).strip()

            if unite_txt and unite_txt.lower() != "qualitatif":
                value_txt = f"{ref_txt} ({unite_txt})"
            else:
                value_txt = f"{ref_txt}"

            if not value_txt.strip():
                value_txt = "Non renseigné"

            delta_txt = f"Cible: {cible_txt}" if cible_txt else "Cible: Non renseignée"
            st.metric(label, value_txt, delta=delta_txt)

# Header with logo (top-right)
c1, c2 = st.columns([4, 1])
with c1:
    st.title("Veltrosia - Tableau de bord et matrice de matérialité")
with c2:
    if safe_logo("logo.png"):
        st.image("logo.png", width=220)

st.markdown(
    "Ce livrable est un complément au travail de session du cours MBA8621. "
    "Il présente un prototype de tableau de bord (KPIs Actions 1 et 2) et la matrice de matérialité de Veltrosia, "
    "à partir des informations consolidées dans le rapport."
)

kpi = pd.read_csv("data_kpi.csv")
mat = pd.read_csv("data_materialite.csv")

# ---------------------------
# 1) Tableau de bord KPI
# ---------------------------
st.header("1) Tableau de bord (KPIs)")

st.caption("Les valeurs de référence et les cibles correspondent aux Tableaux 6 et 7 du rapport de travail de session (Ben Abid et al., 2026, p. 12).")

# Cards - one per KPI per action (reference + target)
st.subheader("Synthèse - KPIs (référence et cible)")
actions = list(kpi["action"].dropna().unique())
action_sel = st.selectbox("Vous pouvez choisir entre action 1 et action 2 ci-dessous :", actions)

kpi_a = kpi[kpi["action"] == action_sel].copy()
kpi_cards(kpi_a[["kpi", "reference", "cible", "unite"]])

st.divider()
st.subheader("Tableau complet (filtrable)")

axes_order = ["Économique", "Territorial", "Vie au travail", "Environnemental", "Gouvernance"]
axe_sel = st.multiselect("Filtrer par axe", axes_order, default=axes_order)
kpi_view = kpi_a[kpi_a["axe"].isin(axe_sel)].copy()
st.dataframe(kpi_view, use_container_width=True)

st.download_button(
    "Télécharger les KPIs (CSV)",
    kpi_view.to_csv(index=False).encode("utf-8"),
    file_name="kpi_action.csv",
    mime="text/csv"
)

# ---------------------------
# 2) Matrice de matérialité
# ---------------------------
st.divider()
st.header("2) Matrice de matérialité")

st.markdown(
    "Comment ces résultats ont été obtenus - "
    "une simulation interne a été réalisée en groupe (réunion en ligne via Bitrix). "
    "Chaque membre a joué un rôle de partie prenante et a attribué des notes sur une échelle de 1 à 5 "
    "(importance pour les parties prenantes et impact sur l’organisation). "
    "Un fichier séparé documente le déroulement détaillé (rôles, votes, arbitrages)."
)

st.markdown(
    "- Hamda Maghroum (Directeur général) - vision stratégique et pilotage.\n"
    "- Imene Ben Abid (Responsable RH) - engagement, santé et conditions de travail.\n"
    "- Abderraouf Ghribi (Responsable Qualité/IMS) - structure, conformité et consolidation.\n"
    "- Ghassen Mefteh (Partie prenante externe) - attentes clients et exigences.\n"
    "- Yosra Bouani (Responsable Environnement) - mobilité, CO2 et sobriété."
)

st.caption("Axes - Importance pour les parties prenantes (Y, 1-5) et Impact sur l’organisation (X, 1-5).")

mat["importance_parties_prenantes"] = pd.to_numeric(mat["importance_parties_prenantes"], errors="coerce")
mat["impact_sur_l_organisation"] = pd.to_numeric(mat["impact_sur_l_organisation"], errors="coerce")

colA, colB, colC = st.columns(3)
with colA:
    x_mid = st.slider("Seuil vertical - Impact sur l’organisation", 1.0, 5.0, 3.0, 0.1)
with colB:
    y_mid = st.slider("Seuil horizontal - Importance pour les parties prenantes", 1.0, 5.0, 3.0, 0.1)
with colC:
    show_labels = st.checkbox("Afficher les labels", value=True)

fig = px.scatter(
    mat,
    x="impact_sur_l_organisation",
    y="importance_parties_prenantes",
    color="axe",
    hover_name="enjeu",
    hover_data=["axe", "importance_parties_prenantes", "impact_sur_l_organisation"],
    title="Matrice de matérialité - Veltrosia"
)

fig.add_vline(x=x_mid, line_width=2, line_dash="dash")
fig.add_hline(y=y_mid, line_width=2, line_dash="dash")

fig.update_layout(
    xaxis=dict(range=[1, 5], title="Impact sur l’organisation (1-5)"),
    yaxis=dict(range=[1, 5], title="Importance pour les parties prenantes (1-5)"),
    legend_title_text="Axe"
)

if show_labels:
    for r in mat.itertuples(index=False):
        fig.add_annotation(x=r.impact_sur_l_organisation, y=r.importance_parties_prenantes, text=r.enjeu, showarrow=False, yshift=10)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Donnees matrice")
st.dataframe(mat, use_container_width=True)

st.download_button(
    "Télécharger la matrice (CSV)",
    mat.to_csv(index=False).encode("utf-8"),
    file_name="materialite.csv",
    mime="text/csv"
)

with st.expander("Références (style APA - UQAM)", expanded=False):
    st.write("Ben Abid, I., Ghribi, A., Maghroum, H., Bouani, Y., & Mefteh, G. (2026, 31 janvier). Travail de session - Groupe IT (MBA8621) [Rapport de cours non publié]. Université du Québec à Montréal, campus Tunis.")
    st.write("Ben Abid, I., Ghribi, A., Maghroum, H., Bouani, Y., & Mefteh, G. (2026). Veltrosia - Complément au travail de session (MBA8621) [Annexe interne non publiée].")
