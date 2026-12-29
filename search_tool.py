import argparse
import requests

def main(search_term, access_token_file):
    with open(access_token_file, 'r') as infile:
        access_token = infile.read()

    print(f"[*] Searching graph.microsoft.com API: '{search_term}'")
    

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Microsoft Graph API Search and Download Tool")
    parser.add_argument("-s", "--search-term", required=True, help="search term for sharepoint/onedrive")
    parser.add_argument("-t", "--token", required=True, help="path to access token file")
    args = parser.parse_args()
    main(args.search_term, args.token)
