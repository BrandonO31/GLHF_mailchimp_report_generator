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
        list_id,      # use the input
        type="saved", # static = tags, saved = segments
        count=10,     # number of segments to retrieve (default is 10, max is 1000)
        offset=0
    )

    print(response)

except ApiClientError as error:
    print("Error: {}".format(error.text))
