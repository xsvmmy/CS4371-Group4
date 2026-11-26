"""Download the CICIoMT2024 Wi-Fi/MQTT attack CSVs (train split) into data/train.

The CIC download site requires a (free) registration and identifies you by a
session cookie, so this script needs that cookie:

  1. Register / log in at https://www.unb.ca/cic/datasets/iomt-dataset-2024.html
     and open the dataset browse page in your browser.
  2. Open DevTools -> Application (Chrome) or Storage (Firefox) -> Cookies ->
     https://cicresearch.ca and copy the value of the cookie named "Token".
  3. Run:
        export CIC_TOKEN='paste-value-here'
        python scripts/download_train_data.py

The cookie expires after about 24 hours. Re-running the script skips files
that already finished downloading, so an interrupted run can just be restarted.
Uses only the Python standard library.
"""
import argparse
import os
import re
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin

BROWSE_URL = ("https://cicresearch.ca/IOTDataset/CICIoMT2024/browse.php"
              "?p=WiFI_and_MQTT%2Fattacks%2FCSV%2Ftrain")
USER_AGENT = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
CHUNK = 1 << 20  # 1 MiB

# The 51 training files listed in the paper's README_DATA.md, used to report
# anything missing after the download.
EXPECTED_FILES = [
    "ARP_Spoofing_train.pcap.csv", "Benign_train.pcap.csv",
    "MQTT-DDoS-Connect_Flood_train.pcap.csv", "MQTT-DDoS-Publish_Flood_train.pcap.csv",
    "MQTT-DoS-Connect_Flood_train.pcap.csv", "MQTT-DoS-Publish_Flood_train.pcap.csv",
    "MQTT-Malformed_Data_train.pcap.csv",
    "Recon-OS_Scan_train.pcap.csv", "Recon-Ping_Sweep_train.pcap.csv",
    "Recon-Port_Scan_train.pcap.csv", "Recon-VulScan_train.pcap.csv",
    *[f"TCP_IP-DDoS-ICMP{i}_train.pcap.csv" for i in range(1, 9)],
    *[f"TCP_IP-DDoS-SYN{i}_train.pcap.csv" for i in range(1, 5)],
    *[f"TCP_IP-DDoS-TCP{i}_train.pcap.csv" for i in range(1, 5)],
    *[f"TCP_IP-DDoS-UDP{i}_train.pcap.csv" for i in range(1, 9)],
    *[f"TCP_IP-DoS-ICMP{i}_train.pcap.csv" for i in range(1, 5)],
    *[f"TCP_IP-DoS-SYN{i}_train.pcap.csv" for i in range(1, 5)],
    *[f"TCP_IP-DoS-TCP{i}_train.pcap.csv" for i in range(1, 5)],
    *[f"TCP_IP-DoS-UDP{i}_train.pcap.csv" for i in range(1, 5)],
]

# The 21 test files listed in README_DATA.md (used when --url points at .../CSV/test).
EXPECTED_TEST_FILES = [
    "ARP_Spoofing_test.pcap.csv", "Benign_test.pcap.csv",
    "MQTT-DDoS-Connect_Flood_test.pcap.csv", "MQTT-DDoS-Publish_Flood_test.pcap.csv",
    "MQTT-DoS-Connect_Flood_test.pcap.csv", "MQTT-DoS-Publish_Flood_test.pcap.csv",
    "MQTT-Malformed_Data_test.pcap.csv",
    "Recon-OS_Scan_test.pcap.csv", "Recon-Ping_Sweep_test.pcap.csv",
    "Recon-Port_Scan_test.pcap.csv", "Recon-VulScan_test.pcap.csv",
    "TCP_IP-DDoS-ICMP1_test.pcap.csv", "TCP_IP-DDoS-ICMP2_test.pcap.csv",
    "TCP_IP-DDoS-SYN_test.pcap.csv", "TCP_IP-DDoS-TCP_test.pcap.csv",
    "TCP_IP-DDoS-UDP1_test.pcap.csv", "TCP_IP-DDoS-UDP2_test.pcap.csv",
    "TCP_IP-DoS-ICMP_test.pcap.csv", "TCP_IP-DoS-SYN_test.pcap.csv",
    "TCP_IP-DoS-TCP_test.pcap.csv", "TCP_IP-DoS-UDP_test.pcap.csv",
]


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


def make_request(url, token):
    return urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Cookie": f"Token={token}",
        "Referer": BROWSE_URL,
    })


def looks_like_html(first_bytes):
    head = first_bytes.lstrip()[:200].lower()
    return head.startswith(b"<") or b"registration required" in head


def find_csv_links(browse_url, token):
    """Return {filename: absolute_url} for every .csv link on the browse page."""
    try:
        with urllib.request.urlopen(make_request(browse_url, token), timeout=60) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200]
        sys.exit(f"Listing page returned HTTP {e.code}: {body.strip()}\n"
                 "Your Token cookie is missing, wrong or expired; copy a fresh one "
                 "from your browser (see the instructions at the top of this script).")

    if "registration required" in html.lower():
        sys.exit("The site says 'Registration required': the Token cookie was not "
                 "accepted. Log in again in your browser and copy a fresh Token.")

    parser = LinkParser()
    parser.feed(html)
    links = {}
    for href in parser.hrefs:
        # Handles both direct links (.../Benign_train.pcap.csv) and download
        # scripts that carry the path in a query string (download.php?f=...csv).
        match = re.search(r"([^/=&?]+\.csv)(?:$|[&#])", unquote(href))
        if match:
            links.setdefault(match.group(1), urljoin(browse_url, href))
    return links


def download(url, dest, token):
    """Stream url to dest via a .part file. Returns bytes written."""
    part = dest + ".part"
    with urllib.request.urlopen(make_request(url, token), timeout=120) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        first = resp.read(CHUNK)
        if looks_like_html(first):
            raise RuntimeError("server sent an HTML page instead of a CSV "
                               "(session expired or link format changed)")
        written = 0
        start = time.time()
        with open(part, "wb") as out:
            chunk = first
            while chunk:
                out.write(chunk)
                written += len(chunk)
                pct = f"{written / total:6.1%}" if total else ""
                mb_s = written / 1e6 / max(time.time() - start, 1e-6)
                print(f"\r    {written / 1e6:8.1f} MB {pct} ({mb_s:.1f} MB/s)", end="", flush=True)
                chunk = resp.read(CHUNK)
        print()
    if total and written != total:
        raise RuntimeError(f"incomplete download ({written} of {total} bytes)")
    os.replace(part, dest)
    return written


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.normpath(os.path.join(script_dir, "..", "data", "train"))

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--token", default=os.environ.get("CIC_TOKEN"),
                    help="value of the 'Token' cookie (default: $CIC_TOKEN)")
    ap.add_argument("--url", default=BROWSE_URL, help="browse page listing the CSVs")
    ap.add_argument("--out", default=default_out, help=f"output folder (default: {default_out})")
    ap.add_argument("--list-only", action="store_true", help="print the files found and exit")
    args = ap.parse_args()

    if not args.token:
        sys.exit("No cookie given. Set CIC_TOKEN or pass --token "
                 "(see the instructions at the top of this script).")
    token = args.token.removeprefix("Token=").strip()

    links = find_csv_links(args.url, token)
    if not links:
        sys.exit("Logged in, but no .csv links were found on the browse page. "
                 "Open it in your browser to check the folder path, then pass it with --url.")

    print(f"Found {len(links)} CSV files on the page.")
    if args.list_only:
        for name in sorted(links):
            print("  " + name)
        return

    os.makedirs(args.out, exist_ok=True)
    failed = []
    for i, name in enumerate(sorted(links), 1):
        dest = os.path.join(args.out, name)
        if os.path.exists(dest):
            print(f"[{i}/{len(links)}] {name}: already downloaded, skipping")
            continue
        print(f"[{i}/{len(links)}] {name}")
        try:
            download(links[name], dest, token)
        except (urllib.error.URLError, RuntimeError, OSError) as e:
            print(f"    FAILED: {e}")
            failed.append(name)

    is_test = "csv%2ftest" in args.url.lower() or "csv/test" in unquote(args.url).lower()
    expected = EXPECTED_TEST_FILES if is_test else EXPECTED_FILES
    split = "test" if is_test else "training"
    missing = sorted(set(expected) - set(os.listdir(args.out)))
    print(f"\nDone. Files are in {args.out}")
    if failed:
        print(f"{len(failed)} downloads failed; re-run the script to retry them: {', '.join(failed)}")
    if missing:
        print(f"{len(missing)} {split} files expected by the paper are not in the folder: {', '.join(missing)}")
    if not failed and not missing:
        print(f"All {len(expected)} {split} files the paper expects are present.")


if __name__ == "__main__":
    main()
