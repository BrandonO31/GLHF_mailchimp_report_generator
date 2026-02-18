from mailchimp_marketing.api_client import ApiClientError
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import get_mailchimp_client

try:
    client = get_mailchimp_client()

    # Prompt user for list_id
    list_id = input("Enter Mailchimp list ID: ").strip()

    response = client.lists.list_segments(
        list_id,
        type="static",      
        count=1000,    
        # since_created_at="2020-01-01T00:00:00+00:00",
        before_created_at="2018-12-31T23:59:59+00:00"
        
        
    )

    print(response)

except ApiClientError as error:
    print("Error: {}".format(error.text))

