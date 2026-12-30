#!/usr/bin/env python3
"""Download ClickUp attachments from short-lived URLs.

Pass one file per line on stdin, as a name, a tab and a URL:

    printf '%s\\t%s\\n' "$name" "$url" | python3 save_attachments.py OUT_DIR

ClickUp URLs can be single-use, so each one is requested exactly once.
The URLs carry an access token. That's why this script never prints them.

You get one line per file: "ok <name> <bytes>" or "FAIL <name> <reason>".
The exit code is 1 if any file failed.
"""
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ALLOWED_HOSTS = (".clickup-attachments.com", ".clickup.com")
TIMEOUT_SECONDS = 60


def save(line, out_dir):
    name, _, url = line.partition("\t")
    name, url = name.strip(), url.strip()
    if not name or name.startswith(".") or "/" in name:
        return False, "FAIL (invalid file name)"
    path = os.path.join(out_dir, name)
    if os.path.exists(path):
        return True, f"ok {name} {os.path.getsize(path)} (already there)"

    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or not (parts.hostname or "").endswith(ALLOWED_HOSTS):
        return False, f"FAIL {name} not a ClickUp https URL"

    # Write to a .part file first, so a broken download never looks complete.
    part = path + ".part"
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            kind = response.headers.get_content_type()
            # An expired link or a login page can answer 200 with HTML.
            if kind == "text/html" and not name.endswith((".html", ".htm")):
                return False, f"FAIL {name} got an HTML page instead of the file"
            size = 0
            with open(part, "wb") as file:
                while chunk := response.read(1 << 16):
                    file.write(chunk)
                    size += len(chunk)
            expected = response.headers.get("Content-Length")
        if size == 0 or (expected and int(expected) != size):
            return False, f"FAIL {name} incomplete ({size} bytes)"
        os.replace(part, path)
        return True, f"ok {name} {size}"
    except urllib.error.HTTPError as error:
        return False, f"FAIL {name} HTTP {error.code}"
    except Exception as error:
        # The message might contain the URL, so report only the error type.
        return False, f"FAIL {name} {type(error).__name__}"
    finally:
        if os.path.exists(part):
            os.remove(part)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: save_attachments.py OUT_DIR < name<TAB>url lines")
    out_dir = sys.argv[1]
    lines = [line for line in sys.stdin.read().splitlines() if line.strip()]
    if not lines:
        sys.exit("no input lines")
    os.makedirs(out_dir, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda line: save(line, out_dir), lines))
    for _, message in results:
        print(message)
    sys.exit(0 if all(ok for ok, _ in results) else 1)


if __name__ == "__main__":
    main()
