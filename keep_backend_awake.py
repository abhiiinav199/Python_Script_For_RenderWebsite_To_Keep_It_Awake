#!/usr/bin/env python3
"""Ping a backend health endpoint on a fixed interval."""

from __future__ import annotations

import argparse
import time
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_URL = ""
DEFAULT_INTERVAL_SECONDS = 30
DEFAULT_TIMEOUT_SECONDS = 15


def ping(url: str, timeout: int) -> None:
    request = Request(url, headers={"User-Agent": "backend-keep-awake/1.0"})
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        with urlopen(request, timeout=timeout) as response:
            status = response.status
            body = response.read(200).decode("utf-8", errors="replace").strip()
            suffix = f" - {body}" if body else ""
            print(f"[{timestamp}] OK {status}{suffix}", flush=True)
    except HTTPError as error:
        print(f"[{timestamp}] HTTP {error.code}: {error.reason}", flush=True)
    except URLError as error:
        print(f"[{timestamp}] ERROR: {error.reason}", flush=True)
    except TimeoutError:
        print(f"[{timestamp}] ERROR: request timed out", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Keep a backend awake by pinging a URL.")
    parser.add_argument("--url", default=DEFAULT_URL, help="URL to ping.")
    parser.add_argument(
        "--interval",
        type=int,
        default=DEFAULT_INTERVAL_SECONDS,
        help="Seconds to wait between pings.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="Seconds before a ping request times out.",
    )
    args = parser.parse_args()

    print(f"Pinging {args.url} every {args.interval} seconds. Press Ctrl+C to stop.")

    try:
        while True:
            ping(args.url, args.timeout)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
