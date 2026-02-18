from mailchimp_marketing.api_client import ApiClientError
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import get_mailchimp_client

try:
    client = get_mailchimp_client()

    list_id = input("Enter list ID: ").strip()
    print("-" * 40)
    keyword = "Gout"  

    response = client.lists.list_segments(
        list_id, 
        count = 1000,
        # before_created_at="2019-12-31T23:59:59+00:00"
        )
    segments = response.get("segments", [])

    for segment in segments:
        # print(f"Checking segment: {segment['name']} (ID: {segment['id']})")
        if keyword.lower() in segment["name"].lower():
            print(f"Segment Name: {segment['name']}")
            print(f"Segment ID: {segment['id']}")
            print(f"Member Count: {segment['member_count']}")
            print("-" * 40)

except ApiClientError as error:
    print("Error: {}".format(error.text))
