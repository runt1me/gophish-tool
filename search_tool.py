#!/usr/bin/python
import argparse
import os
import requests
from tabulate import tabulate


def format_size(size_bytes):
    if size_bytes is None:
        return "Unknown"
    size_bytes = int(size_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"


def search(search_term, headers, size):
    print(f"[*] Searching graph.microsoft.com API: '{search_term}'")
    url = "https://graph.microsoft.com/v1.0/search/query"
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
    files = []
    for container in results.get("value", []):
        for hits_container in container.get("hitsContainers", []):
            for hit in hits_container.get("hits", []):
                resource = hit["resource"]
                files.append({
                    "name": resource.get("name"),
                    "size": resource.get("size"),
                    "drive_id": resource.get("parentReference", {}).get("driveId"),
                    "item_id": resource.get("id"),
                })

    return files


def download_file(headers, drive_id, item_id, file_name, output_dir):
    url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{item_id}/content"
    response = requests.get(url, headers=headers, timeout=120, allow_redirects=True)
    if response.status_code != 200:
        print(f"[!] Failed to download '{file_name}': HTTP {response.status_code}")
        return False

    out_path = os.path.join(output_dir, file_name)
    with open(out_path, "wb") as f:
        f.write(response.content)
    print(f"[+] Downloaded: {out_path}")
    return True


def main(search_term, access_token_file, size, output_dir):
    with open(access_token_file, 'r') as infile:
        access_token = infile.read().replace("\n", "")

    headers = {"Authorization": f"Bearer {access_token}"}
    files = search(search_term, headers, size)

    if not files:
        print("[!] No results found.")
        return

    table_data = []
    for idx, f in enumerate(files):
        table_data.append([idx, f["name"], format_size(f["size"])])

    print(f"\n[*] Found {len(files)} result(s):\n")
    print(tabulate(table_data, headers=["#", "File Name", "Size"], tablefmt="grid"))

    selection = input("\n[?] Enter indices to download (comma-separated), or 'q' to quit: ").strip()
    if selection.lower() == 'q':
        return

    try:
        indices = [int(x.strip()) for x in selection.split(",")]
    except ValueError:
        print("[!] Invalid input. Expected comma-separated integers.")
        return

    for idx in indices:
        if idx < 0 or idx >= len(files):
            print(f"[!] Index {idx} out of range, skipping.")
            continue
        f = files[idx]
        if not f["drive_id"] or not f["item_id"]:
            print(f"[!] Missing drive/item ID for '{f['name']}', skipping.")
            continue
        download_file(headers, f["drive_id"], f["item_id"], f["name"], output_dir)


def main_cli():
    parser = argparse.ArgumentParser(description="Microsoft Graph API Search and Download Tool")
    parser.add_argument("-s", "--search-term", required=True, help="search term for sharepoint/onedrive")
    parser.add_argument("-n", "--number-to-return", default=100, type=int, help="number of search results to return (default: 100)")
    parser.add_argument("-t", "--token", required=True, help="path to access token file")
    parser.add_argument("-o", "--output", default=".", help="directory to save downloaded files (default: CWD)")
    args = parser.parse_args()
    main(args.search_term, args.token, args.number_to_return, args.output)


if __name__ == "__main__":
    main_cli()
