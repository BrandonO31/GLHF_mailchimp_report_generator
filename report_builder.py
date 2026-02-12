"""THis file will define rules for parsing segment name to generate reports"""
import pandas as pd

# Columns / audiences
AUDIENCE_ORDER = ["PSP", "CJ", "PS", "GHLF", "50SN"]

# Hardcoded schema for Therapeutic Areas and Conditions
SCHEMA = [
    {
        "Therapeutic Area": "Rheumatology",
        "Condition": "Rheumatoid Arthritis",
        "segment_keywords": ["Rheum_Rheumatoid Arthritis", "RheumRA", "Rheumatology RA"]
    },
    {
        "Therapeutic Area": "Gastroentrology",
        "Condition": "IBD (e.g. Crohn's Disease, Ulcerative Colitis)",
        "segment_keywords": ["Gastro_IBD", "IBD", "Crohn", "Ulcerative Colitis"]
    },
    {
        "Therapeutic Area": "Respiratory",
        "Condition": "Lung disease (e.g. asthma, COPD, chronic bronchytis, emphysema)",
        "segment_keywords": ["Respiratory_Lung", "Asthma", "COPD", "Chronic bronchitis", "Emphysema"]
    },
    {
        "Therapeutic Area": "Cardiology",
        "Condition": "Heart disease or blood pressure issues (coronary artery disease, hypertension/high blood pressure,  cardiovascular disease, etc)",
        "segment_keywords": ["Cardio", "Heart", "Blood pressure", "Hypertension"]
    },
    {
        "Therapeutic Area": "Rheumatology/Immunology",
        "Condition": "Scleroderma (systemic sclerosis)",
        "segment_keywords": ["Scleroderma"]
    }
]


def map_segment_to_schema(segment_name):
    """
    Matches a segment name to a row in SCHEMA.
    Returns (Therapeutic Area, Condition) if found, else (None, None)
    """
    for row in SCHEMA:
        for keyword in row["segment_keywords"]:
            if keyword.lower() in segment_name.lower():
                return row["Therapeutic Area"], row["Condition"]
    return None, None


def build_dashboard(segments_data):
    """
    segments_data: list of dicts like
        {
            "audience": "PSP",
            "segment_name": "Rheum_Rheumatoid Arthritis",
            "member_count": 422
        }
    Returns a DataFrame ready for Excel export.
    """
    # Initialize dashboard with all counts 0
    dashboard = []
    for row in SCHEMA:
        entry = {
            "Therapeutic Area": row["Therapeutic Area"],
            "Condition": row["Condition"],
        }
        for aud in AUDIENCE_ORDER:
            entry[aud] = 0
        dashboard.append(entry)

    # Fill in member counts from segments_data
    for entry in segments_data:
        audience = entry["audience"]
        seg_name = entry["segment_name"]
        count = entry["member_count"]

        ta, condition = map_segment_to_schema(seg_name)
        if ta is None:
            continue  # skip segments not in schema

        # Find the corresponding row in dashboard
        for row in dashboard:
            if row["Therapeutic Area"] == ta and row["Condition"] == condition:
                row[audience] = count
                break

    df = pd.DataFrame(dashboard)
    df = df[["Therapeutic Area", "Condition"] + AUDIENCE_ORDER]
    return df


def export_to_excel(df, filename="dashboard.xlsx"):
    df.to_excel(filename, index=False)
    print(f"Dashboard exported to {filename}")
