#!/usr/bin/env python3
"""Seed the Vyapari POC with sample buyers and suppliers, then show matches.

Usage:
    1. Start the server:   uvicorn app.main:app --reload
    2. Run this script:    python seed.py
"""

import sys
import httpx

BASE = "http://localhost:8000"

BUYERS = [
    {
        "email": "procurement@megatech.com",
        "company_name": "MegaTech Solutions",
        "user_type": "buyer",
        "description": (
            "Enterprise IT procurement team looking for SaaS productivity tools, "
            "cloud infrastructure services, and cybersecurity solutions for a "
            "5,000-employee organisation migrating to hybrid cloud."
        ),
    },
    {
        "email": "sourcing@greenleaf.com",
        "company_name": "GreenLeaf Manufacturing",
        "user_type": "buyer",
        "description": (
            "Sustainable furniture manufacturer seeking FSC-certified timber, "
            "eco-friendly adhesives, water-based finishes, and recycled metal "
            "hardware for our new zero-waste production line."
        ),
    },
    {
        "email": "ops@brightpath.edu",
        "company_name": "BrightPath Academy",
        "user_type": "buyer",
        "description": (
            "K-12 school network needing bulk office supplies, educational "
            "stationery, classroom furniture, and interactive whiteboard "
            "systems for 15 campuses across the region."
        ),
    },
    {
        "email": "supply@freshbite.com",
        "company_name": "FreshBite Foods",
        "user_type": "buyer",
        "description": (
            "Fast-growing restaurant chain sourcing organic produce, premium "
            "spices, biodegradable food packaging, and commercial kitchen "
            "equipment from certified suppliers."
        ),
    },
    {
        "email": "purchasing@nexauto.com",
        "company_name": "NexAuto Parts",
        "user_type": "buyer",
        "description": (
            "Automotive parts distributor looking for OEM-quality brake pads, "
            "engine sensors, LED lighting modules, and rubber sealing "
            "components from ISO/IATF-certified manufacturers."
        ),
    },
]

SUPPLIERS = [
    {
        "email": "sales@cloudhive.io",
        "company_name": "CloudHive Technologies",
        "user_type": "supplier",
        "description": (
            "Enterprise SaaS provider offering cloud-based project management, "
            "team collaboration, and cybersecurity monitoring platforms with "
            "SOC 2 Type II certification and 99.99% uptime SLA."
        ),
    },
    {
        "email": "export@timberland.co",
        "company_name": "Timberland Sustainable Woods",
        "user_type": "supplier",
        "description": (
            "FSC-certified timber supplier and sawmill providing sustainably "
            "harvested hardwoods, engineered wood panels, and eco-friendly "
            "wood treatment solutions for furniture manufacturers."
        ),
    },
    {
        "email": "b2b@stationeryplus.com",
        "company_name": "StationeryPlus Global",
        "user_type": "supplier",
        "description": (
            "Wholesale supplier of office stationery, educational materials, "
            "bulk paper products, writing instruments, and classroom supplies "
            "with international shipping and volume discounts."
        ),
    },
    {
        "email": "partners@spiceroute.com",
        "company_name": "SpiceRoute Organics",
        "user_type": "supplier",
        "description": (
            "Certified organic spice exporter offering premium turmeric, "
            "black pepper, cardamom, and cumin along with biodegradable "
            "food packaging and cold-chain logistics services."
        ),
    },
    {
        "email": "oem@precisionauto.com",
        "company_name": "Precision Auto Components",
        "user_type": "supplier",
        "description": (
            "IATF 16949-certified manufacturer of automotive brake systems, "
            "engine sensors, LED vehicle lighting, and precision rubber seals "
            "supplying major OEMs and aftermarket distributors worldwide."
        ),
    },
]

SEPARATOR = "─" * 68


def heading(text: str) -> None:
    print(f"\n{SEPARATOR}")
    print(f"  {text}")
    print(SEPARATOR)


def register_users(client: httpx.Client, users: list[dict]) -> list[dict]:
    registered = []
    for u in users:
        r = client.post("/api/users/register", json=u)
        if r.status_code == 201:
            data = r.json()
            print(f"  + {u['company_name']:<35s}  id={data['user_id'][:8]}…")
            registered.append({**u, "user_id": data["user_id"]})
        elif r.status_code == 409:
            print(f"  ~ {u['company_name']:<35s}  (already exists)")
        else:
            print(f"  ! {u['company_name']:<35s}  ERROR {r.status_code}: {r.text}")
    return registered


def show_matches(client: httpx.Client, users: list[dict]) -> None:
    for u in users:
        uid = u.get("user_id")
        if not uid:
            continue
        r = client.post("/api/matches/find", json={"user_id": uid})
        if r.status_code != 200:
            print(f"  Could not find matches for {u['company_name']}: {r.text}")
            continue
        data = r.json()
        matches = data["matches"]
        print(f"\n  {u['company_name']} ({u['user_type']})")
        if not matches:
            print("    No matches found.")
            continue
        for i, m in enumerate(matches, 1):
            bar = "█" * int(m["match_score"] * 20) + "░" * (20 - int(m["match_score"] * 20))
            print(f"    {i}. {m['company_name']:<35s}  {bar}  {m['match_score']:.0%}")


def main() -> None:
    client = httpx.Client(base_url=BASE, timeout=30)

    try:
        client.get("/health").raise_for_status()
    except httpx.ConnectError:
        print("ERROR: Server is not running. Start it first:")
        print("  cd backend && source .venv/bin/activate && uvicorn app.main:app --reload")
        sys.exit(1)

    heading("Registering 5 Buyers")
    buyers = register_users(client, BUYERS)

    heading("Registering 5 Suppliers")
    suppliers = register_users(client, SUPPLIERS)

    heading("Matching: Buyers -> Suppliers")
    show_matches(client, buyers)

    heading("Matching: Suppliers -> Buyers")
    show_matches(client, suppliers)

    print(f"\n{SEPARATOR}")
    print("  Seed complete. Open http://localhost:8000/docs to explore the API.")
    print(SEPARATOR)


if __name__ == "__main__":
    main()
