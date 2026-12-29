#!/usr/bin/python
import argparse
import requests

def main(search_term, access_token_file, size):
    with open(access_token_file, 'r') as infile:
        access_token = infile.read().replace("\n","")

    print(f"[*] Searching graph.microsoft.com API: '{search_term}'")
    url = "https://graph.microsoft.com/v1.0/search/query"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # size -> number of results to return
    payload = {
        "requests": [
            {
                "entityTypes": ["driveItem"],
                "query": {"queryString": search_term},
                "from": 0,
                "size": size
            }
        ]
    }

    response = requests.post(url, headers=headers, json=payload, timeout=90)
    if response.status_code != 200:
        print(f"[!] Got non-200 HTTP response code: {response.status_code}")
        print(f"[!] Access token possibly expired/invalid.")
        exit()

    results = response.json()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Microsoft Graph API Search and Download Tool")
    parser.add_argument("-s", "--search-term", required=True, help="search term for sharepoint/onedrive")
    parser.add_argument("-n", "--number-to-return", default=100, help="number of search results to return (default: 100)")
    parser.add_argument("-t", "--token", required=True, help="path to access token file")
    args = parser.parse_args()
    main(args.search_term, args.token, args.number_to_return)
