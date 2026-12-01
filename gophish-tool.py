import argparse
import os
import requests
import urllib3

from dotenv import load_dotenv
from tabulate import tabulate

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def find_active_campaigns(session, api_url, search_term):
    resp = session.get(
        f"{api_url}/api/campaigns/summary"
    )
    resp.raise_for_status()
    return [c for c in resp.json().get("campaigns") if search_term.lower() in c["name"].lower() and c["status"] == "In progress"]

def poll_campaign(session, api_url, campaign_id):
    poll_endpoint = f"/api/campaigns/{campaign_id}/results"

    response = session.get(api_url+poll_endpoint)

    results = response.json().get('results')
    for r in results:
        print(r)

def main(campaign_name):
    """
        poll gophish api for more creds related to a particular campaign
        1. should search by campaign name to get campaign id(s)
        2. should search across all users for new passwords coming in
    """
    load_dotenv("/root/bin/.env")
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

    for campaign_id in campaign_ids:
        poll_campaign(session, api_url, campaign_id)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GoPhish tool")
    parser.add_argument("-c", "--campaign", required=True, help="Campaign name search term")
    args = parser.parse_args()
    campaign_name = args.campaign.lower()
    main(campaign_name)
