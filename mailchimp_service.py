# This file contains functions to interact with Mailchimp's API for lists and segments. It serves as a service layer that can be imported and used in other parts of the application, such as in route handlers or business logic.

from config import get_mailchimp_client
from mailchimp_marketing.api_client import ApiClientError


client = get_mailchimp_client()

def get_all_lists():
    """Return all audiences/lists."""
    try:
        response = client.lists.get_all_lists()
        return response.get("lists", [])
    except ApiClientError as e:
        print(f"Error fetching lists: {e.text}")
        return []


def get_segments(list_id):
    """Return all segments for a given list ID."""
    try:
        response = client.lists.list_segments(list_id,      # use the input
        type="saved", 
        count=1000,   
        offset=0) 
        return response.get("segments", [])
    except ApiClientError as e:
        print(f"Error fetching segments for list {list_id}: {e.text}")
        return []


def get_segment(list_id, segment_id):
    """Return info for a specific segment."""
    try:
        response = client.lists.get_segment(list_id, segment_id)  
        return response
    except ApiClientError as e:
        print(f"Error fetching segment {segment_id} in list {list_id}: {e.text}")
        return None