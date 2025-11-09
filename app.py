from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import pandas as pd
import os
from datetime import datetime
import re

app = Flask(__name__)
app.secret_key = "secret"

TASKS_FILE = "tasks.csv"
PROGRESS_FILE = "progress.csv"

# -------------------- Fonctions Utilitaires --------------------

def load_tasks():
    if os.path.exists(TASKS_FILE):
        return pd.read_csv(TASKS_FILE)
    df = pd.DataFrame(columns=["Title", "Description", "Priority"])
    df.to_csv(TASKS_FILE, index=False)
    return df

def load_progress(selected_date=None):
    if os.path.exists(PROGRESS_FILE):
        df = pd.read_csv(PROGRESS_FILE)
    else:
        df = pd.DataFrame(columns=["Date", "Task", "Done", "الفجر","الظهر","العصر","المغرب","العشاء","Notes","Wird","Athkar","AthkarCount"])
        df.to_csv(PROGRESS_FILE, index=False)
    if selected_date:
        df = df[df["Date"] == selected_date]
    return df

def extract_count(thikr_text):
    """Extrait le nombre de répétitions d'un Thikr, supporte chiffres occidentaux et arabes orientaux"""
    # Convertir chiffres arabes orientaux en occidentaux
    arabic_nums = '٠١٢٣٤٥٦٧٨٩'
    western_nums = '0123456789'
    translation_table = str.maketrans(arabic_nums, western_nums)
    text = thikr_text.translate(translation_table)
    
    # Chercher un nombre
    match = re.search(r'(\d+)', text)
    return int(match.group(1)) if match else 0

# -------------------- Données --------------------

athkar_dict = {
    1: "سبحان الله 33 مرة",
    2: "الحمد لله 33 مرة",
    3: "الله أكبر 34 مرة",
    4: "أستغفر الله 100 مرة",
    5: "لا إله إلا الله 100 مرة",
    6: "الله أكبر 34 مرة",
    7: "الحمد لله 33 مرة",
    8: "سبحان الله وبحمده 100 مرة",
    9: "سبحان الله العظيم 100 مرة",
    10: "لا حول ولا قوة إلا بالله 50 مرة",
    11: "اللهم صل وسلم على نبينا محمد 100 مرة",
    12: "أستغفر الله وأتوب إليه 70 مرة",
    13: "سبحان الله والحمد لله والله أكبر 33 مرة",
    14: "لا إله إلا الله وحده لا شريك له 100 مرة",
    15: "اللهم اغفر لي ولوالدي 50 مرة",
    16: "اللهم ارزقني حسن الخاتمة 20 مرة",
    17: "سبحان الله وبحمده سبحان الله العظيم 50 مرة",
    18: "أستغفر الله العظيم الذي لا إله إلا هو 70 مرة",
    19: "اللهم صل وسلم على نبينا محمد 100 مرة",
    20: "الحمد لله رب العالمين 33 مرة",
    21: "سبحان الله وبحمده 100 مرة",
    22: "لا إله إلا الله وحده لا شريك له 50 مرة",
    23: "الله أكبر كبيرا 34 مرة",
    24: "الحمد لله كثيرا 33 مرة",
    25: "سبحان الله بكرة وأصيلا 50 مرة",
    26: "أستغفر الله العظيم 100 مرة",
    27: "اللهم صل وسلم على محمد 100 مرة",
    28: "سبحان الله والحمد لله 50 مرة",
    29: "الله أكبر 34 مرة",
    30: "الحمد لله 33 مرة",
    31: "سبحان الله 33 مرة"
}

wird_dict = {
    1: " الكهف",
    2: " يس",
    3: " الرحمن",
    4: " الملك",
    5: " الواقعة",
    6: " السجدة",
    7: " الإنسان",
    8: " النبأ",
    9: " الواقعة",
    10: " يس",
    11: " الرحمن",
    12: " الدخان",
    13: " الصافات",
    14: " الحشر",
    15: " الكهف",
    16: " الملك",
    17: " يس",
    18: " الواقعة",
    19:  "الرحمن",
    20: " الإنسان",
    21: " السجدة",
    22: "النبأ",
    23: " الصافات",
    24: " الدخان",
    25: " الحشر",
    26: " الكهف",
    27: " يس",
    28: " الرحمن",
    29: " الملك",
    30: " الواقعة",
    31: " الإنسان"
}

# -------------------- Route Ajout Tâches --------------------
from flask import request, jsonify
import pandas as pd
import os

@app.route('/delete_task', methods=['POST'])
def delete_task():
    # tente de lire JSON même si headers manquent
    data = request.get_json(force=True, silent=True) or {}
    title = (data.get('Title') or '').strip()
    if not title:
        return jsonify({'success': False, 'error': 'no title'})

    # --- supprimer de tasks.csv ---
    try:
        tasks_df = load_tasks()
        # forcer string et strip
        tasks_df['Title'] = tasks_df['Title'].astype(str).str.strip()
        before = len(tasks_df)
        tasks_df = tasks_df[tasks_df['Title'] != title]
        tasks_df.to_csv(TASKS_FILE, index=False)
        after = len(tasks_df)
    except Exception as e:
        return jsonify({'success': False, 'error': f'tasks delete error: {str(e)}'})

    # --- supprimer de progress.csv ---
    try:
        if os.path.exists(PROGRESS_FILE):
            progress_df = pd.read_csv(PROGRESS_FILE, dtype=str)
            # normaliser colonne Task
            progress_df['Task'] = progress_df['Task'].fillna('').astype(str)
            # garder seulement les lignes qui NE contiennent PAS le titre
            mask = ~progress_df['Task'].str.strip().eq(title)  # exact match
            # aussi retirer si titre figure dans une liste/chaine (ex: "t1; t2")
            mask = mask & ~progress_df['Task'].str.contains(r'(^|;|\s)'+re.escape(title)+r'($|;|\s)', na=False)
            progress_df = progress_df[mask]
            progress_df.to_csv(PROGRESS_FILE, index=False)
    except Exception as e:
        return jsonify({'success': False, 'error': f'progress delete error: {str(e)}'})

    return jsonify({'success': True, 'deleted_from_tasks': before - after})

@app.route('/add_task', methods=['POST'])
def add_task():
    data = request.get_json()
    title = data.get('Title', '').strip()
    desc = data.get('Description', '').strip()
    priority = data.get('Priority', 'Moyenne')
    if title:
        tasks_df = load_tasks()
        tasks_df = pd.concat([tasks_df, pd.DataFrame([{"Title": title, "Description": desc, "Priority": priority}])], ignore_index=True)
        tasks_df.to_csv(TASKS_FILE, index=False)
        return jsonify({'success': True})
    return jsonify({'success': False})

# -------------------- Route Principale --------------------

@app.route("/", methods=["GET", "POST"])
def index():
    today_str = datetime.now().strftime("%Y-%m-%d")
    selected_date = request.form.get("date") or request.args.get("date") or today_str
    selected_dt = datetime.strptime(selected_date, "%Y-%m-%d").date()
   
    prayers = ["الفجر", "الظهر", "العصر", "المغرب", "العشاء"]

    # Déterminer le Wird et Athkar du jour
    idx = selected_dt.day
    wird_text = wird_dict[idx]
    athkar_text = athkar_dict[idx]
    athkar_target = extract_count(athkar_text)

    # Charger tâches et progression
    tasks_df = load_tasks()
    tasks_list = tasks_df.to_dict(orient='records')
    progress = load_progress()
    water_count = 0
    satisfaction_level = 0
    # POST → sauvegarder les données
    if request.method == "POST":
        selected_tasks = request.form.getlist("tasks")
        prayer_status = {p: 1 if request.form.get(p) == "on" else 0 for p in prayers}
        notes_text = request.form.get("notes", "")
        athkar_count = int(request.form.get("athkar_count", 0))
        meals = {
            "breakfast": request.form.get("breakfast", ""),
            "lunch": request.form.get("lunch", ""),
            "dinner": request.form.get("dinner", "")
        }
        goals = [
            request.form.get("goal_1", ""),
             request.form.get("goal_2", ""),
            request.form.get("goal_3", ""),
            request.form.get("goal_4", "")
        ]
        t = [
            request.form.get("t_1", ""),
             request.form.get("t_2", ""),
            request.form.get("t_3", ""),
            request.form.get("t_4", ""),
             request.form.get("t_5", "")
        ]
        water_count = int(request.form.get("water_count", 0))
        water_count = int(request.form.get("water_count", 0))
        satisfaction_level = int(request.form.get("satisfaction_level", 0))

        # Supprimer anciennes lignes pour cette date
        progress = progress[progress["Date"] != selected_date]

        # Ajouter nouvelles lignes
        new_rows = []
        for task in selected_tasks:
            new_rows.append({
                "Date": selected_date,
                "Task": task,
                "Done": True,
                **prayer_status,
                "Notes": notes_text,
                "Wird": wird_text,
                "Athkar": athkar_text,
                "athkarTarget":athkar_target,
                "AthkarCount": athkar_count,
                "Meals_Breakfast": meals["breakfast"],
                "Meals_Lunch": meals["lunch"],
                "Meals_Dinner": meals["dinner"],
               "Goals_1": goals[0],
                "Goals_2": goals[1],
                "Goals_3": goals[2],
                "Goals_4": goals[3],
                "t_1": t[0],
                "t_2": t[1],
                "t_3": t[2],
                "t_4": t[3],
                "t_5": t[4],
                "WaterCount": water_count,
                "SatisfactionLevel": satisfaction_level
            })

        if not new_rows:
            new_rows.append({
                "Date": selected_date,
                "Task": "",
                "Done": False,
                **prayer_status,
                "Notes": notes_text,
                "Wird": wird_text,
                "Athkar": athkar_text,
                "athkarTarget":athkar_target,
                "AthkarCount": athkar_count,"Meals_Breakfast": meals["breakfast"],
                "Meals_Lunch": meals["lunch"],
                "Meals_Dinner": meals["dinner"],
               "Goals_1": goals[0],
                "Goals_2": goals[1],
                "Goals_3": goals[2],
                "Goals_4": goals[3],
                "t_1": t[0],
                "t_2": t[1],
                "t_3": t[2],
                "t_4": t[3],
                "t_5": t[4],
                "WaterCount": water_count,
                "SatisfactionLevel": satisfaction_level
            })

        progress = pd.concat([progress, pd.DataFrame(new_rows)], ignore_index=True)
        progress.to_csv(PROGRESS_FILE, index=False)

        flash("تم حفظ المهام بنجاح", "success")
       
        return redirect(url_for("index", date=selected_date))

    # GET → afficher données existantes
    today_progress = progress[progress["Date"] == selected_date]
    completed_tasks = today_progress["Task"].dropna().tolist() if not today_progress.empty else []
    prayer_status_today = {p: False for p in prayers}
    notes_text = ""
    athkar_count_value = 0
    meals = {"breakfast": "", "lunch": "", "dinner": ""}
    goals = ["", "", "", ""]
    t = [""] * 5
    if not today_progress.empty:
        last_entry = today_progress.iloc[-1]
        for p in prayers:
            prayer_status_today[p] = bool(last_entry.get(p, 0))
        notes_text = last_entry.get("Notes", "")
        athkar_count_value = int(last_entry.get("AthkarCount", 0))
        meals["breakfast"] = last_entry.get("Meals_Breakfast", "")
        meals["lunch"] = last_entry.get("Meals_Lunch", "")
        meals["dinner"] = last_entry.get("Meals_Dinner", "")
        goals = [
        last_entry.get("Goals_1", ""),
        last_entry.get("Goals_2", ""),
        last_entry.get("Goals_3", ""),
        last_entry.get("Goals_4", "")
        ]
        t = [
        last_entry.get("t_1", ""),
        last_entry.get("t_2", ""),
        last_entry.get("t_3", ""),
        last_entry.get("t_4", ""),
         last_entry.get("t_5", ""),
        ]
        water_count = int(last_entry.get("WaterCount", 0))
        satisfaction_level = int(last_entry.get("SatisfactionLevel", 0))

    return render_template(
        "index.html",
        date=selected_date,
        tasks=tasks_list,
        completed=completed_tasks,
        prayers=prayer_status_today,
        notes=notes_text,
        wird=wird_text,
        athkar=athkar_text,
        athkar_target=athkar_target,
        athkar_count_value=athkar_count_value,
        meals=meals,
        goals=goals,
        t=t,
        water_count=water_count,
        satisfaction_level=satisfaction_level,
        datetime=datetime
    )


if __name__ == "__main__":
    app.run(debug=True)
