#!/usr/bin/python
import argparse
import json
import os
import requests
import urllib3

from time import sleep
from dotenv import load_dotenv
from tabulate import tabulate

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
SEEN = set()

def find_active_campaigns(session, api_url, search_term):
    resp = session.get(
        f"{api_url}/api/campaigns/summary"
    )
    resp.raise_for_status()
    return [c for c in resp.json().get("campaigns") if search_term.lower() in c["name"].lower() and c["status"] == "In progress"]

def poll_campaign(session, api_url, campaign_id):
    resp = session.get(f"{api_url}/api/campaigns/{campaign_id}")
    resp.raise_for_status()
    campaign = resp.json()

    timeline = campaign.get("timeline", [])

    new_creds = []
    for event in timeline:
        if event.get("message") != "Submitted Data":
            continue

        email = event.get("email", "unknown")
        timestamp = event.get("time", "")
        key = (campaign_id, email, timestamp)
        if key in SEEN:
            continue
        SEEN.add(key)

        details = json.loads(event.get("details", "{}"))
        payload = details.get("payload", {})
        password = payload.get("password", [""])[0]

        entry = [email, password, timestamp]
        new_creds.append(entry)

    # TODO: fire callback functions/actions when new creds come in.
    # ideas: ropctool, roadrecon, findmeaccess, graphrunner, o365 login workflow? duo push?

    # not using tabulate here so that alignment stays consistent between different campaigns
    for email, password, timestamp in new_creds:
        print(f"{email:<40} {password:<30} {timestamp}")

def main(campaign_name, dotenv_path):
    """
        poll gophish api for more creds related to a particular campaign
        - searches by campaign name to get campaign id(s)
        - searches all events for new passwords coming in

        should fire callback functions/tools for when passwords arrive
    """
    load_dotenv(dotenv_path)
    api_key = os.getenv("GOPHISH_API_KEY")
    api_url = os.getenv("GOPHISH_API_URL")

    session = requests.Session()
    session.verify = False
    session.headers.update({"Authorization": f"Bearer {api_key}"})

    print(f"[*] Searching active campaigns with term: '{campaign_name}'...")
    active_campaigns = find_active_campaigns(session, api_url, campaign_name)
    if not active_campaigns:
        print(f"[-] No active campaigns found matching '{campaign_name}' -- exiting.")
        exit()

    table = [[c["id"], c["name"]] for c in active_campaigns]
    print(tabulate(table, headers=["ID", "Campaign Name"], tablefmt="plain"))
    print()

    choice = input("[**] Please enter the IDs that you want to monitor, space-separated: ")
    campaign_ids = [num for num in choice.split()]
    print(f"[*] You selected: {campaign_ids}")

    while True:
        for campaign_id in campaign_ids:
            poll_campaign(session, api_url, campaign_id)
        sleep(3)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GoPhish tool")
    parser.add_argument("-c", "--campaign", required=True, help="Campaign name search term")
    parser.add_argument("--dotenv-path", required=False, default="/root/bin/.env", help="Path to .env file")
    args = parser.parse_args()
    campaign_name = args.campaign.lower()
    main(campaign_name, args.dotenv_path)
