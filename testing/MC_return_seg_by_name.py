from mailchimp_marketing.api_client import ApiClientError
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import get_mailchimp_client

AUDIENCE_IDS = {
    "PSP": "e0b05b1451",  # GHLF COVID-19 Support Program
    "CJ": "2a31b3d2f0",   # CreakyJoints
    "PS": "7c515b76d6",   # ArthritisPower
    "GHLF": "8fc376e9ac", # GHLF
    "50SN": "7a423dd451"  # 50 State Network
}

try:
    client = get_mailchimp_client()
    keyword = "EMPHYSEMA"
    count = 1000

    user_input = input("Search a specific audience? (Y/N): ").strip().upper()

    if user_input == "Y":
        audience_choice = input("Enter audience (PSP, CJ, PS, GHLF, 50SN): ").strip().upper()

        if audience_choice not in AUDIENCE_IDS:
            print("Invalid audience.")
            sys.exit()

        audiences_to_search = {audience_choice: AUDIENCE_IDS[audience_choice]}
    else:
        audiences_to_search = AUDIENCE_IDS

    for audience_name, list_id in audiences_to_search.items():
        print("\n" + "#" * 70)
        print(f"### AUDIENCE: {audience_name}")
        print("#" * 70)

        offset = 0
        found_any = False

        while True:
            response = client.lists.list_segments(
                list_id,
                count=count,
                offset=offset
            )

            segments = response.get("segments", [])
            total_items = response.get("total_items", 0)

            if not segments:
                break

            for segment in segments:
                if keyword.lower() in segment["name"].lower():
                    found_any = True
                    print(f"Segment Name: {segment['name']}")
                    print(f"Segment ID: {segment['id']}")
                    print(f"Created At: {segment.get('created_at')}")
                    print(f"Member Count: {segment.get('member_count')}")
                    print("-" * 40)

            offset += count
            if offset >= total_items:
                break

        if not found_any:
            print("No matching segments found.")

        print("#" * 70 + "\n")

except ApiClientError as error:
    print(f"Error: {error.text}")