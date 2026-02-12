import os
from dotenv import load_dotenv
import mailchimp_marketing as MailchimpMarketing

load_dotenv()

API_KEY = os.getenv("MAILCHIMP_API_KEY")
SERVER_PREFIX = os.getenv("MAILCHIMP_SERVER_PREFIX")


def get_mailchimp_client():
    if not API_KEY or not SERVER_PREFIX:
        raise ValueError("Mailchimp API key or server prefix not set in environment variables.")

    client = MailchimpMarketing.Client()
    client.set_config({
        "api_key": API_KEY,
        "server": SERVER_PREFIX
    })

    return client
