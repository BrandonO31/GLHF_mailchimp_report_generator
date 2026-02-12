from mailchimp_service import get_all_lists, get_segments, get_segment
from report_builder import build_dashboard, export_to_excel
import pandas as pd

#These are fixed values for the list based on the spreadsheet example Santiago gave me
AUDIENCE_COLUMNS = ["PSP", "CJ", "PS", "GHLF", "50SN"]

CONDITION_ROW_MAPPING = {
    "RA": ("Rheumatology", "Rheumatoid Arthritis"),
    "IBD": ("Gastroentrology", "IBD (e.g. Crohn's Disease, Ulcerative Colitis)"),
    "Respiratory": ("Respiratory", "Lung disease (e.g. asthma, COPD, chronic bronchytis, emphysema)"),
    "Cardiovascular": ("Cardiology", "Heart disease or blood pressure issues (coronary artery disease, hypertension/high blood pressure,  cardiovascular disease, etc)"),
    "Scleroderma": ("Rheumatology/Immunology", "Scleroderma (systemic sclerosis)")
}

dashboard = [
    {"Therapeutic Area": "Rheumatology", "Condition": "Rheumatoid Arthritis", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Gastroentrology", "Condition": "IBD (e.g. Crohn's Disease, Ulcerative Colitis)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Respiratory", "Condition": "Lung disease (e.g. asthma, COPD, chronic bronchytis, emphysema)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Cardiology", "Condition": "Heart disease or blood pressure issues (coronary artery disease, hypertension/high blood pressure,  cardiovascular disease, etc)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Rheumatology/Immunology", "Condition": "Scleroderma (systemic sclerosis)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
]

#segment data

AUDIENCE_IDS = {
    "PSP": "YOUR_PSP_LIST_ID",
    "CJ": "YOUR_CJ_LIST_ID",
    "PS": "YOUR_PS_LIST_ID",
    "GHLF": "YOUR_GHLF_LIST_ID",
    "50SN": "YOUR_50SN_LIST_ID"
}

# segments_data = [
#     {"segment_name": "PSP_IBD_metrics", "member_count": 1453},
#     {"segment_name": "GHLF_RA_2026", "member_count": 422},
#     {"segment_name": "CJ_Respiratory_Q1", "member_count": 876},
#     {"segment_name": "GHLF_Respiratory_Q1", "member_count": 520},
#     {"segment_name": "50SN_Scleroderma_2025", "member_count": 12},
# ]

# Update the dashboard
for seg in segments_data:
    seg_name = seg["segment_name"]
    member_count = seg["member_count"]

    # Split segment name: first part = audience, second part = condition
    parts = seg_name.split("_")
    if len(parts) < 2:
        continue  # skip malformed names

    audience_code = parts[0]
    condition_code = parts[1]

    if audience_code not in AUDIENCE_COLUMNS:
        continue  # skip unknown audience
    if condition_code not in CONDITION_ROW_MAPPING:
        continue  # skip unknown condition

    ta, condition = CONDITION_ROW_MAPPING[condition_code]

    # Find the row in the dashboard and update the column
    for row in dashboard:
        if row["Therapeutic Area"] == ta and row["Condition"] == condition:
            row[audience_code] = member_count
            break

# Convert to DataFrame and export
df = pd.DataFrame(dashboard)
print(df)
