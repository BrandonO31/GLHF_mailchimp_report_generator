from mailchimp_marketing.api_client import ApiClientError
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import get_mailchimp_client

try:
  client = get_mailchimp_client()

  list_id = input("Enter list ID: ").strip()

  response = client.lists.list_segments(
    list_id , # list ID, found in URL on Mailchimp dashboard & by running MC_list_audiences.py
    type="static", # static = tags, saved = segments
    count=10, # number of segments to retrieve (default is 10, max is 1000), returns the oldest first
    offset=0) 
  print(response)
except ApiClientError as error:
  print("Error: {}".format(error.text))
