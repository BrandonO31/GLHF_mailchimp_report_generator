from mailchimp_marketing.api_client import ApiClientError
import sys
import os
# Add root directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import get_mailchimp_client

try:
    client = get_mailchimp_client()
    
    response = client.lists.get_all_lists(
        count = 15
    )

    print("Mailchimp Audiences:")
    for audience in response.get("lists", []):
        print(f"Name: {audience['name']}, ID: {audience['id']}")

except ApiClientError as error:
    print("Error: {}".format(error.text))
