import streamlit as st
import pandas as pd
from datetime import date

# =====================
# CONFIGURATION DE BASE
# =====================
st.set_page_config(page_title="Mon Journal Quotidien", layout="wide")

# =====================
# STYLE GLOBAL
# =====================
st.markdown("""
<style>
body { background: linear-gradient(135deg, #f0f4f8, #d9e2ec); font-family: 'Segoe UI', sans-serif;}
h1 { color: #2c3e50; text-align:center; margin-bottom:30px; }
.line-card { background: #ffffffaa; border-radius:15px; padding:10px 15px; margin-bottom:10px; box-shadow:2px 2px 15px rgba(0,0,0,0.1); transition: all 0.2s;}
.line-card:hover { transform: translateY(-3px); box-shadow:4px 4px 25px rgba(0,0,0,0.2);}
.task-title { font-size:16px; color:#34495e; font-weight:600; }
.task-status { font-weight:bold; color:#1abc9c; }
.section-title { color:#34495e; border-bottom:1px solid #bdc3c7; padding-bottom:5px; margin-top:20px;}
</style>
""", unsafe_allow_html=True)

# =====================
# CHARGEMENT DES FICHIERS
# =====================
try:
    tasks = pd.read_csv("tasks.csv")
except FileNotFoundError:
    tasks = pd.DataFrame(columns=["Title"])
    tasks.to_csv("tasks.csv", index=False)

try:
    progress = pd.read_csv("progress.csv")
except FileNotFoundError:
    progress = pd.DataFrame(columns=["Date", "Task", "Status"])
    progress.to_csv("progress.csv", index=False)

# =====================
# SÉLECTION DE LA DATE
# =====================
selected_date = st.date_input("📆 Choisis la date :", value=date.today())

# =====================
# FONCTION POUR AFFICHER LES TÂCHES D'UN JOUR
# =====================
def affiche_cahier_par_date(date_selectionnee):
    line_number = 1
    st.markdown("<h2 class='section-title'>📝 Cahier de Tâches du Jour</h2>", unsafe_allow_html=True)
    today_progress = progress[progress["Date"] == str(date_selectionnee)].copy()
    task_options = [""] + tasks["Title"].tolist()
    new_rows = []
    num_lines = 10
    for i in range(num_lines):
        # Si aucune tâche existante → formulaire vide
        if today_progress.empty:
            col1, col2 = st.columns([8,2])
            choice = col1.selectbox(f"Ligne {i+1}", options=task_options, key=f"task_select_{i}")
            custom_task = col1.text_input("Ou écris une nouvelle tâche", "", key=f"task_input_{i}")
            final_task = custom_task if custom_task.strip() != "" else choice
            status = col2.selectbox("", ["Todo", "Done"], key=f"status_{i}")
            
            if final_task.strip() != "":
                new_rows.append({"Date": str(date_selectionnee), "Task": final_task, "Status": status})
                if custom_task.strip() != "" and custom_task not in tasks["Title"].tolist():
                    tasks.loc[len(tasks)] = [custom_task]
        else:
            # Affiche les tâches existantes avec statut
            for j, row in today_progress.iterrows():
                col1, col2 = st.columns([8,2])
                choice = col1.selectbox(f"Ligne {i+1}", options=task_options, index=task_options.index(row["Task"]) if row["Task"] in task_options else 0, key=f"task_select_{j}")
                custom_task = col1.text_input("Ou écris une nouvelle tâche", value="" if row["Task"] in task_options else row["Task"], key=f"task_input_{j}")
                final_task = custom_task if custom_task.strip() != "" else choice
                status = col2.selectbox("", ["Todo", "Done"], index=0 if row["Status"]=="Todo" else 1, key=f"status_{j}")
            
                if final_task.strip() != "":
                    new_rows.append({"Date": str(date_selectionnee), "Task": final_task, "Status": status})
                    if custom_task.strip() != "" and custom_task not in tasks["Title"].tolist():
                        tasks.loc[len(tasks)] = [custom_task]
            

    # Sauvegarde automatique
    progress_filtered = progress[progress["Date"] != str(date_selectionnee)]
    progress_updated = pd.concat([progress_filtered, pd.DataFrame(new_rows)], ignore_index=True)
    progress_updated.to_csv("progress.csv", index=False)
    tasks.to_csv("tasks.csv", index=False)

# =====================
# APPEL DE LA FONCTION
# =====================
affiche_cahier_par_date(selected_date)

# =====================
# ʿIBĀDĀT (PRIÈRES)
# =====================
st.markdown("<h2 class='section-title'>🕌 ʿIbādāt du jour</h2>", unsafe_allow_html=True)
prayers = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
for prayer in prayers:
    st.checkbox(prayer, key=f"{selected_date}_{prayer}")

# =====================
# ADHKĀR
# =====================
st.markdown("<h2 class='section-title'>🌞🌙 Adhkar</h2>", unsafe_allow_html=True)
adhkar = {
    "🌞 Adhkar du matin": "اللّهـمَّ أَصْبَـحْنا وَأَصْبَـحَ المـلكُ لله...",
    "🌙 Adhkar du soir": "اللّهـمَّ أَمْسَيْـنا وَأَمْسـى المـلكُ لله..."
}
for titre, texte in adhkar.items():
    st.markdown(f"<div class='line-card'><b>{titre}</b><br><span style='font-size:14px; color:#555;'>{texte}</span></div>", unsafe_allow_html=True)

# =====================
# NOTES PERSONNELLES
# =====================
st.markdown("<h2 class='section-title'>📔 Notes du Jour</h2>", unsafe_allow_html=True)
note = st.text_area("Ajoute tes réflexions ou souvenirs du jour ici...", key=f"note_{selected_date}")
st.info("💡 Tes notes ne sont pas encore sauvegardées (fonction à venir).")
