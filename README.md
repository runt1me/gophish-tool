# gophish-tool
Tool to monitor active GoPhish campaigns and fire additional tooling as credentials come in.

# Dependencies

The code requires the following environment variables to be defined in your environment or in a dotenv file.
```
api_key = os.getenv("GOPHISH_API_KEY")
api_url = os.getenv("GOPHISH_API_URL")
```

# Example
At the moment, the tool polls the gophish API for whichever campaigns you want to monitor and prints new credentials as they are entered.
```
gophish-tool.py -c acme
[*] Searching active campaigns with term: 'acme'...
  ID  Campaign Name
2395  ACME MS365 Outage -- Group 1
2396  ACME MS365 Outage -- Group 2
2397  ACME MS365 Outage -- Group 3
2398  ACME MS365 Outage -- Group 4

[**] Please enter the IDs that you want to monitor, space-separated: 2395 2396 2397 2398
[*] You selected: ['2395', '2396', '2397', '2398']
ryan.thomas@acme.com             hunter2                        2026-11-30T19:43:31.004035606Z
taryn.thomas@acme.com            hunter3                        2026-12-01T03:36:28.139508088Z
```
