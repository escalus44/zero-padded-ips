#!/usr/bin/env python3
"""
Chunk IPs from a CIDR into text files.

- Skips network & broadcast (uses ip_network.hosts()).
- Writes N IPs per file (default 16).
- Output files are numbered and zero-padded for neat sorting.

Usage:
    python chunk_ips.py 192.168.123.0/24 --per-file 16 --out ./out_ips
"""

import argparse
from ipaddress import ip_network
from pathlib import Path
from math import ceil

def chunked(iterable, size):
    """Yield lists of length 'size' (last may be shorter)."""
    chunk = []
    for item in iterable:
        chunk.append(str(item))
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk

def main():
    parser = argparse.ArgumentParser(description="Split a CIDR's usable IPs into text files.")
    parser.add_argument("cidr", help="CIDR block, e.g. 192.168.123.0/24")
    parser.add_argument("--per-file", type=int, default=16, help="IPs per file (default: 16)")
    parser.add_argument("--out", default="ips_out", help="Output directory (default: ips_out)")
    args = parser.parse_args()

    # Build list of usable hosts (excludes network & broadcast)
    net = ip_network(args.cidr, strict=False)
    hosts = list(net.hosts())

    if not hosts:
        raise SystemExit(f"No usable host addresses found in {args.cidr}.")

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    # Determine padding for filenames
    total_files = ceil(len(hosts) / args.per_file)
    pad = max(2, len(str(total_files)))

    count_written = 0
    file_index = 0
    for file_index, chunk in enumerate(chunked(hosts, args.per_file), start=1):
        fname = outdir / f"block_{file_index:0{pad}d}.txt"
        with fname.open("w", encoding="utf-8") as f:
            f.write("\n".join(chunk) + "\n")
        count_written += len(chunk)

    print(f"CIDR: {args.cidr}")
    print(f"Usable IPs: {len(hosts)}")
    print(f"IPs per file: {args.per_file}")
    print(f"Files written: {total_files} -> {outdir.resolve()}")
    if len(hosts) % args.per_file != 0:
        print(f"Last file contains {len(hosts) % args.per_file} IPs.")

if __name__ == "__main__":
    main()
