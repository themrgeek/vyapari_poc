#!/usr/bin/env python3
"""End-to-end demo of the Vyapari POC flow.

Walks through every feature in sequence:
  1. Register a buyer and a supplier
  2. Find semantic matches
  3. Create a match record
  4. Generate an outreach email (LLM or mock)
  5. Save, approve, and send the email
  6. Start a negotiation and exchange messages
  7. Accept the deal

Usage:
    1. Start the server:   uvicorn app.main:app --reload
    2. Run this script:    python demo.py
"""

import sys
import time
import httpx

BASE = "http://localhost:8000"
SEPARATOR = "─" * 68


def heading(step: int, text: str) -> None:
    print(f"\n{'═' * 68}")
    print(f"  STEP {step}: {text}")
    print(f"{'═' * 68}")


def sub(text: str) -> None:
    print(f"\n  ▸ {text}")


def ok(text: str) -> None:
    print(f"    ✓ {text}")


def show_json(data: dict, indent: int = 4) -> None:
    import json
    for line in json.dumps(data, indent=2).splitlines():
        print(f"{' ' * indent}{line}")


def fail(msg: str) -> None:
    print(f"\n  ✗ FAILED: {msg}")
    sys.exit(1)


def post(client: httpx.Client, path: str, json: dict | None = None, expect: int = 200) -> dict:
    r = client.post(path, json=json)
    if r.status_code not in (expect, 200, 201):
        fail(f"{path} returned {r.status_code}: {r.text}")
    return r.json()


def get(client: httpx.Client, path: str) -> dict:
    r = client.get(path)
    if r.status_code != 200:
        fail(f"{path} returned {r.status_code}: {r.text}")
    return r.json()


def main() -> None:
    client = httpx.Client(base_url=BASE, timeout=30)

    try:
        client.get("/health").raise_for_status()
    except httpx.ConnectError:
        print("ERROR: Server is not running. Start it first:")
        print("  cd backend && source .venv/bin/activate && uvicorn app.main:app --reload")
        sys.exit(1)

    ts = int(time.time())

    # ── Step 1: Register ─────────────────────────────────────────────

    heading(1, "Register a Buyer and a Supplier")

    buyer = post(client, "/api/users/register", {
        "email": f"demo-buyer-{ts}@example.com",
        "company_name": "QuickServe Restaurants",
        "user_type": "buyer",
        "description": (
            "Regional restaurant chain with 25 locations looking for reliable "
            "suppliers of fresh produce, premium spices, biodegradable takeaway "
            "packaging, and commercial kitchen equipment."
        ),
    }, expect=201)
    ok(f"Buyer registered:   QuickServe Restaurants  (id={buyer['user_id'][:8]}…)")

    supplier = post(client, "/api/users/register", {
        "email": f"demo-supplier-{ts}@example.com",
        "company_name": "OrganicHarvest Distributors",
        "user_type": "supplier",
        "description": (
            "Wholesale distributor of certified organic vegetables, fruits, "
            "and herbs with farm-to-door cold-chain delivery, serving hotels, "
            "restaurants, and catering businesses across the region."
        ),
    }, expect=201)
    ok(f"Supplier registered: OrganicHarvest Distributors  (id={supplier['user_id'][:8]}…)")

    buyer_id = buyer["user_id"]
    supplier_id = supplier["user_id"]

    # ── Step 2: Find Matches ─────────────────────────────────────────

    heading(2, "Find Matches for the Buyer")

    matches_resp = post(client, "/api/matches/find", {"user_id": buyer_id})
    matches = matches_resp["matches"]
    sub(f"Found {len(matches)} match(es):")
    for i, m in enumerate(matches, 1):
        bar = "█" * int(m["match_score"] * 20) + "░" * (20 - int(m["match_score"] * 20))
        print(f"      {i}. {m['company_name']:<35s}  {bar}  {m['match_score']:.0%}")

    if not matches:
        ok("No pre-existing suppliers to match against (run seed.py first for richer results)")
        best_match_uid = supplier_id
        best_company = "OrganicHarvest Distributors"
        best_score = 0.85
    else:
        best = matches[0]
        best_match_uid = best["user_id"]
        best_company = best["company_name"]
        best_score = best["match_score"]

    ok(f"Best match: {best_company} ({best_score:.0%})")

    # ── Step 3: Create Match Record ──────────────────────────────────

    heading(3, "Create a Match Record")

    match_record = post(client, "/matches/", {
        "buyer_id": buyer_id,
        "supplier_id": best_match_uid,
        "match_score": best_score,
    }, expect=201)
    match_id = match_record["id"]
    ok(f"Match record created: {match_id[:8]}…  (status={match_record['status']})")

    # ── Step 4: Generate Email ───────────────────────────────────────

    heading(4, "Generate Outreach Email")

    email = post(client, "/api/emails/generate", {"match_id": match_id})
    sub(f"Email from {email['buyer_company']} → {email['supplier_company']}")
    sub(f"Generated via: {email['source']}")
    print()
    for line in email["content"].splitlines():
        print(f"    │ {line}")
    print()
    ok("Email content generated")

    # ── Step 5: Save, Approve, Send ──────────────────────────────────

    heading(5, "Save → Approve → Send Email")

    saved = post(client, "/api/emails/save", {
        "match_id": match_id,
        "content": email["content"],
    }, expect=201)
    draft_id = saved["draft_id"]
    ok(f"Draft saved:    {draft_id[:8]}…  (approved={saved['approved']})")

    approved = post(client, f"/api/emails/approve/{draft_id}")
    ok(f"Draft approved:  {draft_id[:8]}…  (approved={approved['approved']})")

    sent = post(client, f"/api/emails/send/{draft_id}")
    ok(f"Email sent:     {draft_id[:8]}…  (sent={sent['sent']})  [simulated]")

    # ── Step 6: Negotiation ──────────────────────────────────────────

    heading(6, "Negotiate the Deal")

    neg = post(client, "/api/negotiate/start", {"match_id": match_id}, expect=201)
    deal_id = neg["deal_id"]
    ai_opener = neg["messages"][0]["content"]
    sub(f"Negotiation started: {deal_id[:8]}…")
    print(f"    AI: {ai_opener[:100]}…")

    conversation = [
        "What pricing can you offer for weekly deliveries to 25 locations?",
        "Can you guarantee next-day delivery for urgent orders?",
        "What are your payment terms for a 12-month contract?",
    ]

    for user_msg in conversation:
        print(f"\n    You: {user_msg}")
        resp = post(client, "/api/negotiate/respond", {
            "deal_id": deal_id,
            "message": user_msg,
        })
        print(f"    AI:  {resp['ai_message']['content'][:120]}…")
        ok(f"Status: {resp['status']}")

    # ── Step 7: Accept ───────────────────────────────────────────────

    heading(7, "Accept the Deal")

    accepted = post(client, "/api/negotiate/accept", {"deal_id": deal_id})
    ok(f"Deal {deal_id[:8]}… → status={accepted['status']}")
    ok(accepted["message"])

    # ── Summary ──────────────────────────────────────────────────────

    print(f"\n{'═' * 68}")
    print("  DEMO COMPLETE — Full Vyapari POC Flow")
    print(f"{'═' * 68}")
    print(f"""
    Buyer:        QuickServe Restaurants
    Supplier:     {best_company}
    Match Score:  {best_score:.0%}
    Email:        Generated ({email['source']}), saved, approved, sent
    Negotiation:  3 rounds of discussion → Deal accepted
    """)
    print(f"  Open http://localhost:8000/docs to explore all endpoints.")
    print(f"{'═' * 68}\n")


if __name__ == "__main__":
    main()
