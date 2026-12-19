#!/usr/bin/env python3
"""Offline subnet calculator: IP/CIDR in, network facts out.

No network calls, no dependencies — Python 3.9+ standard library only.
Built with AI assistance under Mohamed's supervision and review.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import sys


def parse_network(text: str) -> ipaddress.IPv4Network | ipaddress.IPv6Network:
    """Parse '192.168.1.10/24', '192.168.1.10 255.255.255.0', or a bare IP (/32 or /128)."""
    text = text.strip()
    if " " in text:  # "IP netmask" form
        ip_part, mask_part = text.split(None, 1)
        return ipaddress.ip_network(f"{ip_part}/{mask_part.strip()}", strict=False)
    if "/" not in text:  # bare address -> host route
        addr = ipaddress.ip_address(text)
        return ipaddress.ip_network(f"{addr}/{addr.max_prefixlen}", strict=False)
    return ipaddress.ip_network(text, strict=False)


def describe(network: ipaddress.IPv4Network | ipaddress.IPv6Network) -> dict:
    """Return the facts a network learner usually needs, as plain data."""
    total = network.num_addresses
    if isinstance(network, ipaddress.IPv4Network):
        if network.prefixlen >= 31:
            # /31 point-to-point (RFC 3021): both addresses usable. /32: the host itself.
            usable = total
            first, last = network.network_address, network.broadcast_address
        else:
            usable = total - 2
            first = network.network_address + 1
            last = network.broadcast_address - 1
        broadcast = str(network.broadcast_address)
        wildcard = str(network.hostmask)
    else:
        usable = total
        first, last = network.network_address, network.broadcast_address
        broadcast = None  # IPv6 has no broadcast address
        wildcard = None

    info = {
        "network": str(network),
        "version": network.version,
        "prefix_length": network.prefixlen,
        "netmask": str(network.netmask),
        "wildcard_mask": wildcard,
        "network_address": str(network.network_address),
        "broadcast_address": broadcast,
        "first_usable": str(first),
        "last_usable": str(last),
        "total_addresses": total,
        "usable_hosts": usable,
        "is_private": network.is_private,
        "is_loopback": network.is_loopback,
        "is_link_local": network.is_link_local,
        "is_multicast": network.is_multicast,
    }
    if isinstance(network, ipaddress.IPv4Network):
        info["network_binary"] = ".".join(
            f"{octet:08b}" for octet in network.network_address.packed
        )
        info["netmask_binary"] = ".".join(
            f"{octet:08b}" for octet in network.netmask.packed
        )
    return info


def smallest_prefix_for_hosts(hosts: int, version: int = 4) -> int:
    """Smallest prefix length whose usable-host count fits `hosts` (IPv4 reserves 2)."""
    if hosts < 1:
        raise ValueError("hosts must be at least 1")
    max_prefix = 32 if version == 4 else 128
    for prefix in range(max_prefix, -1, -1):
        total = 2 ** (max_prefix - prefix)
        usable = total if (version == 6 or prefix >= 31) else total - 2
        if usable >= hosts:
            return prefix
    raise ValueError(f"{hosts} hosts do not fit in an IPv{version} network")


def contains(network_text: str, address_text: str) -> bool:
    network = parse_network(network_text)
    address = ipaddress.ip_address(address_text.strip())
    if address.version != network.version:
        raise ValueError("address and network versions differ")
    return address in network


LABELS = {
    "en": {
        "network": "Network (CIDR)", "netmask": "Netmask",
        "wildcard_mask": "Wildcard mask", "network_address": "Network address",
        "broadcast_address": "Broadcast address", "first_usable": "First usable host",
        "last_usable": "Last usable host", "total_addresses": "Total addresses",
        "usable_hosts": "Usable hosts", "is_private": "Private range",
        "network_binary": "Network (binary)", "netmask_binary": "Netmask (binary)",
    },
    "ar": {
        "network": "الشبكة (CIDR)", "netmask": "قناع الشبكة",
        "wildcard_mask": "قناع الوايلدكارد", "network_address": "عنوان الشبكة",
        "broadcast_address": "عنوان البرودكاست", "first_usable": "أول هوست قابل للاستخدام",
        "last_usable": "آخر هوست قابل للاستخدام", "total_addresses": "إجمالي العناوين",
        "usable_hosts": "الهوستات القابلة للاستخدام", "is_private": "نطاق خاص (Private)",
        "network_binary": "الشبكة (ثنائي)", "netmask_binary": "القناع (ثنائي)",
    },
}


def format_text(info: dict, lang: str = "en") -> str:
    labels = LABELS[lang]
    lines = []
    for key, label in labels.items():
        value = info.get(key)
        if value is None:
            continue
        if isinstance(value, bool):
            value = ("yes" if value else "no") if lang == "en" else ("أيوه" if value else "لا")
        if isinstance(value, int):
            value = f"{value:,}"
        lines.append(f"{label:<34} {value}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Offline subnet calculator — network, broadcast and usable hosts from any IP/CIDR."
    )
    parser.add_argument("target", nargs="?", help="e.g. 192.168.1.10/24 or '192.168.1.10 255.255.255.0'")
    parser.add_argument("--hosts", type=int, help="how many usable hosts do you need? prints the smallest fitting prefix")
    parser.add_argument("--contains", metavar="IP", help="check whether IP belongs to the given network")
    parser.add_argument("--lang", choices=["en", "ar"], default="en", help="output language (default: en)")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON output")
    args = parser.parse_args(argv)

    try:
        if args.hosts is not None:
            prefix = smallest_prefix_for_hosts(args.hosts)
            result = {"hosts_needed": args.hosts, "smallest_prefix": f"/{prefix}"}
            print(json.dumps(result) if args.json else
                  f"{args.hosts:,} usable hosts need at least a /{prefix} subnet")
            return 0
        if not args.target:
            parser.error("give a target like 192.168.1.10/24, or use --hosts")
        if args.contains:
            inside = contains(args.target, args.contains)
            if args.json:
                print(json.dumps({"network": args.target, "address": args.contains, "inside": inside}))
            elif args.lang == "ar":
                print(f"{args.contains} {'داخل' if inside else 'خارج'} الشبكة {args.target}")
            else:
                print(f"{args.contains} is {'inside' if inside else 'outside'} {args.target}")
            return 0 if inside else 1
        info = describe(parse_network(args.target))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(info, indent=2) if args.json else format_text(info, args.lang))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
