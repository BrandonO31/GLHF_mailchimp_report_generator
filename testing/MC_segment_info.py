from mailchimp_marketing.api_client import ApiClientError
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import get_mailchimp_client
try:
  client = get_mailchimp_client()

  list_id = input("Enter list ID: ").strip()
  segment_id = input("Enter segment ID: ").strip()

  response = client.lists.get_segment(list_id, segment_id) 
  member_count = response["member_count"]
  print(member_count)

#   print(response)
except ApiClientError as error:
  print("Error: {}".format(error.text))
