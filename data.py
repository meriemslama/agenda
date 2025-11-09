import pandas as pd

# Création des données pour le CSV
tasks = [
    {"Title": "قراءة القرآن", "Description": "قراءة مقطع يومي من القرآن", "Priority": "عالية"},
   
    {"Title": "الدراسة", "Description": "مراجعة أو تعلم درس جديد", "Priority": "متوسطة"},
    {"Title": "الرياضة", "Description": "ممارسة نشاط بدني لمدة 20 دقيقة", "Priority": "متوسطة"},
    {"Title": "مساعدة شخص", "Description": "القيام بعمل طيب تجاه أحد", "Priority": "منخفضة"},
    {"Title": "النوم مبكرًا", "Description": "الذهاب إلى النوم قبل الساعة 11 مساءً", "Priority": "منخفضة"},
    {"Title": "التأمل", "Description": "أخذ وقت للتفكير الذاتي والتدبر", "Priority": "منخفضة"},
    {"Title": "تنظيم اليوم", "Description": "تخطيط المهام والأهداف اليومية", "Priority": "متوسطة"},
    {"Title": "شرب الماء", "Description": "شرب ما لا يقل عن 1.5 لتر من الماء", "Priority": "منخفضة"},
    {"Title": "الابتسامة", "Description": "منح ابتسامة صادقة لأحد", "Priority": "منخفضة"}
]

# Conversion en DataFrame
df_tasks = pd.DataFrame(tasks)

# Sauvegarde en fichier CSV dans le système
df_tasks.to_csv("tasks.csv", index=False)
"tasks.csv créé dans le répertoire courant."
