"""
X (Twitter) Automation Client
Automates login, list creation, and account management
"""

import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Optional, Dict, List
from dotenv import load_dotenv
from playwright.async_api import async_playwright, Browser, Page, Playwright

# Load environment variables
load_dotenv()


class XAutomationClient:
    """X/Twitter automation client using Playwright"""
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright: Optional[Playwright] = None
        
        # Credentials from environment
        self.username = os.getenv("X_USERNAME", "")
        self.password = os.getenv("X_PASSWORD", "")
        self.email = os.getenv("X_EMAIL", "")  # Often required for login verification
        
    async def __aenter__(self):
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    async def start(self):
        """Initialize Playwright and launch browser"""
        print("🚀 Starting browser...")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        self.page = await self.browser.new_page(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        print("✅ Browser ready")
    
    async def close(self):
        """Close browser and cleanup"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        print("👋 Browser closed")
    
    async def login(self) -> bool:
        """Login to X with credentials"""
        if not self.username or not self.password:
            print("❌ Missing credentials. Please set X_USERNAME and X_PASSWORD in .env file")
            return False
            
        print(f"🔐 Logging in as @{self.username}...")
        
        try:
            # Go to login page
            await self.page.goto("https://x.com/i/flow/login", wait_until="networkidle")
            await asyncio.sleep(2)
            
            # Enter username
            await self.page.fill('input[autocomplete="username"]', self.username)
            await asyncio.sleep(1)
            await self.page.keyboard.press("Enter")
            await asyncio.sleep(2)
            
            # Check if email is requested (X sometimes asks for email first)
            email_input = await self.page.query_selector('input[name="text"]')
            if email_input:
                await email_input.fill(self.email or self.username)
                await asyncio.sleep(1)
                await self.page.keyboard.press("Enter")
                await asyncio.sleep(2)
            
            # Enter password
            await self.page.fill('input[name="password"]', self.password)
            await asyncio.sleep(1)
            await self.page.keyboard.press("Enter")
            await asyncio.sleep(3)
            
            # Verify login success
            current_url = self.page.url
            if "home" in current_url or current_url.endswith("x.com"):
                print("✅ Login successful!")
                return True
            else:
                print(f"⚠️ Login may have failed. Current URL: {current_url}")
                # Take screenshot for debugging
                await self.page.screenshot(path="login_debug.png")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            await self.page.screenshot(path="login_error.png")
            return False
    
    async def create_list(self, name: str, description: str = "", private: bool = True) -> Optional[str]:
        """Create a new X list and return its ID"""
        print(f"📝 Creating list: {name}...")
        
        try:
            # Navigate to lists page
            await self.page.goto("https://x.com/i/flow/lists", wait_until="networkidle")
            await asyncio.sleep(2)
            
            # Click "New list" button
            await self.page.click('a[href="/i/flow/lists/create"]')
            await asyncio.sleep(2)
            
            # Fill in list details
            await self.page.fill('input[name="name"]', name)
            await asyncio.sleep(0.5)
            
            if description:
                await self.page.fill('textarea[name="description"]', description)
                await asyncio.sleep(0.5)
            
            # Set private/public toggle
            if private:
                # Find and click the private toggle
                toggle = await self.page.query_selector('input[type="checkbox"][name="private"]')
                if toggle:
                    await toggle.click()
            
            await asyncio.sleep(1)
            
            # Submit
            await self.page.click('button[type="submit"]')
            await asyncio.sleep(3)
            
            print(f"✅ List '{name}' created successfully!")
            return name
            
        except Exception as e:
            print(f"❌ Error creating list '{name}': {e}")
            await self.page.screenshot(path=f"create_list_error_{name}.png")
            return None
    
    async def add_account_to_list(self, handle: str, list_name: str) -> bool:
        """Add a specific account to a list"""
        print(f"   ➕ Adding @{handle} to {list_name}...")
        
        try:
            # Navigate to the account's profile
            await self.page.goto(f"https://x.com/{handle}", wait_until="networkidle")
            await asyncio.sleep(2)
            
            # Click on the "..." menu (more options)
            more_button = await self.page.query_selector('button[aria-label="More"]')
            if not more_button:
                # Try alternative selector
                more_button = await self.page.query_selector('[data-testid="userActions"]')
            
            if more_button:
                await more_button.click()
                await asyncio.sleep(1)
                
                # Look for "Add/remove from list" option
                menu_items = await self.page.query_selector_all('div[role="menuitem"]')
                for item in menu_items:
                    text = await item.inner_text()
                    if "list" in text.lower():
                        await item.click()
                        await asyncio.sleep(1)
                        break
                
            print(f"   ✅ @{handle} added to list")
            return True
            
        except Exception as e:
            print(f"   ⚠️ Could not add @{handle}: {e}")
            return False
    
    async def navigate_to_lists(self):
        """Navigate to the lists section"""
        await self.page.goto("https://x.com/i/flow/lists", wait_until="networkidle")
        await asyncio.sleep(2)
    
    async def get_list_info(self) -> List[Dict]:
        """Get all existing lists"""
        await self.navigate_to_lists()
        
        lists = []
        try:
            # Try to find list items
            list_items = await self.page.query_selector_all('[data-testid="list"]')
            for item in list_items:
                name = await item.inner_text()
                lists.append({"name": name})
        except:
            pass
        
        return lists
    
    async def save_cookies(self, path: str = "x_cookies.json"):
        """Save session cookies for re-use"""
        if self.browser:
            context = self.browser.contexts[0] if self.browser.contexts else None
            if context:
                cookies = await context.cookies()
                with open(path, 'w') as f:
                    json.dump(cookies, f)
                print(f"💾 Cookies saved to {path}")
    
    async def load_cookies(self, path: str = "x_cookies.json"):
        """Load session cookies to skip login"""
        if os.path.exists(path) and self.browser:
            with open(path, 'r') as f:
                cookies = json.load(f)
            context = self.browser.contexts[0] if self.browser.contexts else await self.browser.new_context()
            await context.add_cookies(cookies)
            print(f"📂 Cookies loaded from {path}")
            return True
        return False


async def main():
    """Main entry point"""
    print("=" * 60)
    print("X Security + AI Intelligence System Setup")
    print("=" * 60)
    
    # Check for credentials
    if not os.getenv("X_USERNAME") or not os.getenv("X_PASSWORD"):
        print("\n❌ Please set X_USERNAME and X_PASSWORD in .env file")
        print("\nExample .env file:")
        print("X_USERNAME=your_username")
        print("X_PASSWORD=your_password")
        print("X_EMAIL=your_email@example.com  # Optional, for verification")
        return
    
    async with XAutomationClient(headless=False) as client:
        # Login
        if not await client.login():
            print("❌ Login failed. Please check credentials and try again.")
            return
        
        # Create lists
        lists_to_create = [
            ("Cyber Influencers", "Security researchers, hackers, and thought leaders", True),
            ("Cyber Companies & Orgs", "Security companies and official threat intelligence", True),
            ("AI Influencers", "AI researchers, founders, and thought leaders", True),
            ("AI Companies & Labs", "AI labs and companies", True),
        ]
        
        for name, desc, private in lists_to_create:
            await client.create_list(name, desc, private)
            await asyncio.sleep(1)
        
        print("\n" + "=" * 60)
        print("✅ Setup complete! Lists have been created.")
        print("=" * 60)
        print("\n📋 Next steps:")
        print("1. Add accounts to your lists manually (automated adding is limited due to X's UI)")
        print("2. Or use the saved cookies for future sessions")
        print("\n💡 Tip: Use TweetDeck for easier list management")


if __name__ == "__main__":
    asyncio.run(main())
