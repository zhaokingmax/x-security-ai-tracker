#!/usr/bin/env python3
"""
X Security + AI Intelligence System
Main entry point for automation and setup

Usage:
    python main.py --setup        # Create lists and add accounts
    python main.py --csv         # Generate CSV for manual import
    python main.py --guide       # Show step-by-step manual guide
    python main.py --verify       # Verify credentials work
"""

import argparse
import asyncio
import csv
import os
import sys
from pathlib import Path

# Import local modules
from data.accounts import ACCOUNTS, get_all_unique_accounts


def generate_csv(filepath: str = "x_accounts_import.csv"):
    """Generate CSV file for manual import into X"""
    
    print("📊 Generating CSV for manual import...")
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Handle', 'List', 'Category', 'Priority', 'Notes'])
        
        for category, data in ACCOUNTS.items():
            list_name = data['name']
            for account in data['accounts']:
                writer.writerow([
                    f"@{account['handle']}",
                    list_name,
                    category,
                    account['priority'],
                    account['notes']
                ])
    
    print(f"✅ CSV saved to: {filepath}")
    print(f"   Total accounts: {len(get_all_unique_accounts())}")
    return filepath


def print_manual_guide():
    """Print step-by-step manual setup guide"""
    
    accounts = get_all_unique_accounts()
    
    print("\n" + "=" * 70)
    print("🐦 X SECURITY + AI INTELLIGENCE SYSTEM - MANUAL SETUP GUIDE")
    print("=" * 70)
    
    print("\n📋 PHASE 1: CREATE LISTS (4 lists)")
    print("-" * 50)
    print("""
1. Go to https://x.com and log in
2. Click on your profile picture → "Lists"
3. Click "Create new list" button
4. Create the following 4 lists (set as Private):

   List 1: Cyber Influencers
   Description: Security researchers, hackers,   List 2 and thought leaders
   
: Cyber Companies & Orgs  
   Description: Security companies and official threat intelligence
   
   List 3: AI Influencers
   Description: AI researchers, founders, and thought leaders
   
   List 4: AI Companies & Labs
   Description: AI labs and companies
""")
    
    print("\n📋 PHASE 2: ADD ACCOUNTS TO LISTS")
    print("-" * 50)
    print("For each account below, search for them and add to the appropriate list:\n")
    
    # Print by category
    for category, data in ACCOUNTS.items():
        print(f"\n=== {data['name']} ===")
        print(f"List: {data['name']}")
        print("-" * 40)
        
        # Group by priority
        critical = [a for a in data['accounts'] if a['priority'] == 'critical']
        high = [a for a in data['accounts'] if a['priority'] == 'high']
        medium = [a for a in data['accounts'] if a['priority'] == 'medium']
        
        print("\n🔴 CRITICAL (Add first):")
        for a in critical:
            print(f"   @{a['handle']} - {a['notes']}")
        
        print("\n🟡 HIGH:")
        for a in high:
            print(f"   @{a['handle']} - {a['notes']}")
            
        print("\n🟢 MEDIUM:")
        for a in medium:
            print(f"   @{a['handle']} - {a['notes']}")
    
    print("\n" + "=" * 70)
    print("📋 PHASE 3: CONFIGURE NOTIFICATIONS")
    print("-" * 50)
    print("""
For CRITICAL accounts, enable notifications:
1. Go to account profile
2. Click the bell icon
3. Select "All tweets"

Recommended accounts for notifications:
""")
    
    critical_accounts = [a for a in accounts if a['priority'] == 'critical']
    for a in critical_accounts[:15]:  # Top 15
        print(f"   @{a['handle']}")
    
    print("\n" + "=" * 70)
    print("📋 PHASE 4: SAVE ADVANCED SEARCHES")
    print("-" * 50)
    print("""
Save these searches in X for quick access:

Search 1: Security Keywords
Query: cybersecurity OR "zero day" OR CVE OR ransomware OR "data breach" min_faves:50
Save as: Security Alerts

Search 2: AI Keywords  
Query: AI OR "LLM" OR "GPT" OR "Claude" OR "Grok" OR "model release" min_faves:100
Save as: AI Updates

Search 3: Breaking News
Query: "breaking" OR "just in" OR "confirmed" (from:verified OR from:CISAJen)
Save as: Breaking News
""")


async def run_automation():
    """Run the Playwright automation"""
    try:
        from x_client import XAutomationClient
    except ImportError:
        print("❌ Playwright not installed. Run: pip install playwright")
        return False
    
    print("\n🔄 Starting automation...\n")
    
    headless = os.getenv("HEADLESS", "false").lower() == "true"
    
    async with XAutomationClient(headless=headless) as client:
        # Login
        if not await client.login():
            print("\n❌ Login failed!")
            print("\nPlease check:")
            print("1. Your credentials are correct")
            print("2. X might require additional verification (check browser)")
            return False
        
        # Create lists
        print("\n📝 Creating lists...")
        
        lists = [
            ("Cyber Influencers", "Security researchers and thought leaders", True),
            ("Cyber Companies & Orgs", "Security companies and threat intel", True),
            ("AI Influencers", "AI researchers and founders", True),
            ("AI Companies & Labs", "AI labs and companies", True),
        ]
        
        for name, desc, private in lists:
            result = await client.create_list(name, desc, private)
            if result:
                print(f"   ✅ Created: {name}")
            await asyncio.sleep(1)
        
        print("\n" + "=" * 50)
        print("✅ Automation complete!")
        print("=" * 50)
        
        # Note about manual adding
        print("""
⚠️  NOTE: Due to X's UI complexity, account addition is best done manually.

📋 Quick add method:
1. Search for @handle in X
2. Click ... (more) menu on profile
3. Select "Add/remove from lists"
4. Select the appropriate list

The complete account list has been generated in:
- x_accounts_import.csv (for manual reference)
- Run with --csv flag to regenerate
""")
        
        return True


def main():
    parser = argparse.ArgumentParser(
        description="X Security + AI Intelligence System Setup"
    )
    parser.add_argument(
        "--setup", 
        action="store_true",
        help="Run automation to create lists"
    )
    parser.add_argument(
        "--csv",
        action="store_true", 
        help="Generate CSV for manual import"
    )
    parser.add_argument(
        "--guide",
        action="store_true",
        help="Show step-by-step manual setup guide"
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify credentials are set"
    )
    
    args = parser.parse_args()
    
    # If no args, show help
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n" + "=" * 50)
        print("QUICK START:")
        print("=" * 50)
        print("1. Edit credentials in x_client.py or set environment variables")
        print("2. python main.py --guide    # For manual setup")
        print("3. python main.py --csv       # Generate account list")
        print("4. python main.py --setup    # Try automation (requires Playwright)")
        return
    
    # Handle commands
    if args.csv:
        generate_csv()
    
    if args.guide:
        print_manual_guide()
    
    if args.verify:
        username = os.getenv("X_USERNAME")
        password = os.getenv("X_PASSWORD")
        
        if username and password:
            print(f"✅ Credentials found for: @{username}")
        else:
            print("❌ Credentials not found!")
            print("Please set X_USERNAME and X_PASSWORD environment variables")
    
    if args.setup:
        asyncio.run(run_automation())


if __name__ == "__main__":
    main()
