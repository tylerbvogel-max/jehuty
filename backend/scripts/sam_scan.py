#!/usr/bin/env python3
"""Standalone CLI script: scan SAM.gov for aerospace small business opportunities.

Usage:
    python scripts/sam_scan.py              # Print opportunities to stdout
    python scripts/sam_scan.py --sync       # Sync to database, then print digest
    python scripts/sam_scan.py --digest     # Print digest from database (no API call)

Requires JEHUTY_SAM_API_KEY environment variable (except --digest).
Get a free key at https://api.sam.gov
"""

import asyncio
import os
import sys

# Add backend to path so we can import app modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def _print_no_key_message():
    print("""
╔══════════════════════════════════════════════════════════════╗
║              SAM.gov API Key Not Found                       ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  To use the SAM.gov Opportunity Radar, you need a free       ║
║  API key from the U.S. government:                           ║
║                                                              ║
║  1. Go to https://api.sam.gov                                ║
║  2. Click "Sign Up" and create an account                    ║
║  3. Request an API key (instant, no approval needed)         ║
║  4. Set the environment variable:                            ║
║                                                              ║
║     export JEHUTY_SAM_API_KEY="your-key-here"                ║
║                                                              ║
║  Or add to your .env file:                                   ║
║     JEHUTY_SAM_API_KEY=your-key-here                         ║
║                                                              ║
║  Then run this script again.                                 ║
║                                                              ║
║  Cost: $0 — SAM.gov API is 100% free.                        ║
╚══════════════════════════════════════════════════════════════╝
""")


async def _scan():
    from app.services.sam_service import (
        fetch_all_opportunities,
        NOTICE_TYPE_LABELS,
    )

    api_key = os.environ.get("JEHUTY_SAM_API_KEY", "")
    if not api_key:
        _print_no_key_message()
        sys.exit(1)

    print("Scanning SAM.gov for aerospace small business opportunities...")
    print("(10 NAICS codes, ~70 seconds with rate limiting)\n")

    try:
        opportunities = await fetch_all_opportunities(api_key, verbose=True)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    if not opportunities:
        print("No matching opportunities found.")
        return

    print(f"Found {len(opportunities)} opportunities:\n")
    print("=" * 80)

    for i, opp in enumerate(opportunities, 1):
        notice_type = NOTICE_TYPE_LABELS.get(opp.get("notice_type", ""), opp.get("notice_type", "?"))
        deadline = ""
        if opp.get("response_deadline"):
            deadline = opp["response_deadline"].strftime("%Y-%m-%d")

        print(f"\n{i}. {opp['title']}")
        print(f"   Agency:    {opp.get('agency') or 'N/A'}")
        print(f"   Type:      {notice_type}")
        print(f"   NAICS:     {opp.get('naics_code') or 'N/A'}")
        print(f"   Set-Aside: {opp.get('set_aside') or 'N/A'}")
        print(f"   Deadline:  {deadline or 'TBD'}")
        print(f"   Sol#:      {opp.get('solicitation_number') or 'N/A'}")
        if opp.get("place_of_performance"):
            print(f"   Location:  {opp['place_of_performance']}")
        if opp.get("contact_email"):
            print(f"   Contact:   {opp.get('contact_name', '')} <{opp['contact_email']}>")
        if opp.get("url"):
            print(f"   Link:      {opp['url']}")

    print(f"\n{'=' * 80}")
    print(f"Total: {len(opportunities)} opportunities")


async def _sync():
    from app.database import init_db
    from app.services.sam_service import sync_opportunities

    api_key = os.environ.get("JEHUTY_SAM_API_KEY", "")
    if not api_key:
        _print_no_key_message()
        sys.exit(1)

    print("Syncing SAM.gov opportunities to database...\n")
    await init_db()

    try:
        result = await sync_opportunities(api_key)
        print(f"Sync complete:")
        print(f"  New:     {result['new']}")
        print(f"  Updated: {result['updated']}")
        print(f"  Total:   {result['total']}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Print digest after sync
    print("\n")
    await _digest()


async def _digest():
    from app.database import init_db, async_session
    from app.services.sam_service import generate_digest

    await init_db()
    async with async_session() as db:
        digest = await generate_digest(db)
        print(digest)


def main():
    args = sys.argv[1:]

    if "--help" in args or "-h" in args:
        print(__doc__)
        sys.exit(0)

    if "--sync" in args:
        asyncio.run(_sync())
    elif "--digest" in args:
        asyncio.run(_digest())
    else:
        asyncio.run(_scan())


if __name__ == "__main__":
    main()
