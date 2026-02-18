from mailchimp_service import get_all_lists, get_segments, get_segment
from report_builder import build_dashboard, export_to_excel
import pandas as pd


#These are fixed values for the list based on the spreadsheet example Santiago gave me
AUDIENCE_COLUMNS = ["PSP", "CJ", "PS", "GHLF", "50SN"]

# CONDITION_ROW_MAPPING = {
#     "RA": ("Rheumatology", "Rheumatoid Arthritis"),
#     "IBD": ("Gastroentrology", "IBD (e.g. Crohn's Disease, Ulcerative Colitis)"),
#     "Respiratory": ("Respiratory", "Lung disease (e.g. asthma, COPD, chronic bronchytis, emphysema)"),
#     "Cardiovascular": ("Cardiology", "Heart disease or blood pressure issues (coronary artery disease, hypertension/high blood pressure,  cardiovascular disease, etc)"),
#     "Scleroderma": ("Rheumatology/Immunology", "Scleroderma (systemic sclerosis)")
# }

#Dashboard - list of dicts, where each dict is a row | Key: column name, Value: cell value

dashboard = [
    {"Therapeutic Area": "Rheumatology", "Condition": "Rheumatoid Arthritis", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Rheumatology", "Condition": "Gout", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Gastroentrology", "Condition": "IBD (e.g. Crohn's Disease, Ulcerative Colitis)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Respiratory", "Condition": "Lung disease (e.g. asthma, COPD, chronic bronchytis, emphysema)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Cardiology", "Condition": "Heart disease or blood pressure issues (coronary artery disease, hypertension/high blood pressure, cardiovascular disease, etc)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
    {"Therapeutic Area": "Rheumatology/Immunology", "Condition": "Scleroderma (systemic sclerosis)", "PSP": 0, "CJ": 0, "PS": 0, "GHLF": 0, "50SN": 0},
]

#All relevant segment ID's

AUDIENCE_IDS = {
    "PSP": "e0b05b1451",
    "CJ": "2a31b3d2f0",
    "PS": "7c515b76d6", #confirm if this is Arthritis power
    "GHLF": "8fc376e9ac",
    "50SN": "7a423dd451"
}

#Rheumatoid Arthritis segment IDS for each audience

# Use testing/MC_get_seg_by_name to find segment IDs for Gout and update the corresponding dict accordingly

RA_SEGMENT_IDS = {
    "PSP": "48262",
    "CJ": "53190",
    "PS": "3304785", 
    "GHLF": "52630",
    "50SN": "53014"
}


GOUT_SEGMENT_IDS = {
    "PSP": "48417",
    "CJ": "44753",
    "PS": "44757",
    "GHLF": "52570",
    "50SN": "53502"
}



#Grabbing member_counts for Rheumatoid Arthritis tags for corresponding audiences TESTING PURPOSES

# CJ_response = get_segment(AUDIENCE_IDS["CJ"], "53190")
# member_count = CJ_response["member_count"]
# print(f"Member count for CJ - Rheumatoid Arthritis is {member_count}")

# PSP_response = get_segment(AUDIENCE_IDS["PSP"], "48262")
# member_count = PSP_response["member_count"]
# print(f"Member count for PSP - Rheumatoid Arthritis is {member_count}")

# GHLF_response = get_segment(AUDIENCE_IDS["GHLF"], "52630")
# member_count = GHLF_response["member_count"]
# print(f"Member count for GHLF - Rheumatoid Arthritis is {member_count}")

# _50SN_response = get_segment(AUDIENCE_IDS["50SN"], "53014")
# member_count = _50SN_response["member_count"]
# print(f"Member count for 50SN - Rheumatoid Arthritis is {member_count}")

# PS_response = get_segment(AUDIENCE_IDS["PS"], "3304785")
# member_count = PS_response["member_count"]
# print(f"Member count for PS - Rheumatoid Arthritis is {member_count}\n")

#__________________________________________________________________________________________________________________



# Updating dashboard w real member_counts
for audience in AUDIENCE_COLUMNS:
    response = get_segment(AUDIENCE_IDS[audience], RA_SEGMENT_IDS[audience])
    response2 = get_segment(AUDIENCE_IDS[audience], GOUT_SEGMENT_IDS[audience])
    dashboard[0][audience] = response["member_count"]
    dashboard[1][audience] = response2["member_count"]






df = pd.DataFrame(dashboard)
print(df)



