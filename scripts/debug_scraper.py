#!/usr/bin/env python3
"""
Debug version of the faculty scraper to analyze website structure
"""

import requests
from bs4 import BeautifulSoup
import json
import os
import re
import time
from urllib.parse import urljoin
from pathlib import Path

def debug_website_structure():
    """Debug the website structure to understand how to extract faculty data"""

    base_url = "https://sls.westlake.edu.cn"
    faculty_url = f"{base_url}/Our_Faculty"

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })

    try:
        print(f"🔍 Fetching page: {faculty_url}")
        response = session.get(faculty_url, timeout=30)
        print(f"📊 Status Code: {response.status_code}")
        print(f"📏 Content Length: {len(response.content)} bytes")
        print(f"🌐 Final URL: {response.url}")

        if response.status_code != 200:
            print(f"❌ HTTP Error: {response.status_code}")
            return False

        soup = BeautifulSoup(response.content, 'html.parser')

        # Save HTML for inspection
        debug_dir = Path(__file__).parent / 'debug'
        debug_dir.mkdir(exist_ok=True)

        with open(debug_dir / 'faculty_page.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        print(f"💾 HTML saved to: {debug_dir / 'faculty_page.html'}")

        # Analyze page structure
        print("\n🔍 ANALYZING PAGE STRUCTURE:")
        print("=" * 50)

        # Check title
        title = soup.find('title')
        print(f"📖 Page Title: {title.get_text().strip() if title else 'No title'}")

        # Look for common faculty-related patterns
        print("\n🔍 Searching for faculty-related elements:")

        # Try different selectors
        selectors_to_try = [
            '.faculty-member', '.member', '.person', '.staff', '.profile',
            '.card', 'article', '.faculty-card', '.people-item', '.team-member',
            '.instructor', '.professor', '.researcher', '.faculty', '.bio'
        ]

        for selector in selectors_to_try:
            elements = soup.select(selector)
            if elements:
                print(f"✅ Found {len(elements)} elements with selector: '{selector}'")

                # Show first element structure
                if len(elements) > 0:
                    first_elem = elements[0]
                    print(f"   First element classes: {first_elem.get('class', [])}")
                    print(f"   First element text preview: {first_elem.get_text()[:100]}...")
            else:
                print(f"❌ No elements found with selector: '{selector}'")

        # Look for images
        print(f"\n🖼️ Found {len(soup.find_all('img'))} images total")

        # Look for links
        print(f"🔗 Found {len(soup.find_all('a'))} links total")

        # Search for text patterns
        print("\n🔍 Searching for name patterns:")
        text_content = soup.get_text()

        # Look for Dr./Prof. patterns
        dr_matches = re.findall(r'(Dr\.?\s+[A-Za-z\s]+|Prof\.?\s+[A-Za-z\s]+|Professor\s+[A-Za-z\s]+)', text_content)
        print(f"👨‍🏫 Found {len(dr_matches)} potential faculty names:")
        for i, match in enumerate(dr_matches[:10]):  # Show first 10
            print(f"   {i+1}. {match.strip()}")

        # Look for specific sections
        print("\n🔍 Looking for specific sections:")

        # Check for main content areas
        main_areas = soup.find_all(['main', 'section', 'div'], class_=re.compile(r'(main|content|faculty|staff|people)', re.I))
        print(f"📄 Found {len(main_areas)} main content areas")

        # Look for grid/list structures
        grid_elements = soup.find_all(['div', 'ul', 'ol'], class_=re.compile(r'(grid|list|row|col)', re.I))
        print(f"📋 Found {len(grid_elements)} grid/list structures")

        # Check if it's a JavaScript-rendered page
        scripts = soup.find_all('script')
        js_content = ' '.join([script.get_text() for script in scripts if script.get_text()])

        if 'react' in js_content.lower() or 'vue' in js_content.lower() or 'angular' in js_content.lower():
            print("⚠️  WARNING: This appears to be a JavaScript-rendered page!")
            print("   Faculty data might be loaded dynamically via AJAX")

        # Look for AJAX endpoints
        if 'ajax' in js_content.lower() or 'fetch' in js_content.lower() or 'api' in js_content.lower():
            print("🌐 Detected potential AJAX/API calls")

        # Save text content for analysis
        with open(debug_dir / 'page_text.txt', 'w', encoding='utf-8') as f:
            f.write(text_content)
        print(f"💾 Text content saved to: {debug_dir / 'page_text.txt'}")

        return True

    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def try_alternative_urls():
    """Try alternative URLs that might have faculty data"""

    base_url = "https://sls.westlake.edu.cn"
    alternative_urls = [
        f"{base_url}/Our_Faculty",
        f"{base_url}/faculty",
        f"{base_url}/people",
        f"{base_url}/staff",
        f"{base_url}/team",
        f"{base_url}/en/Our_Faculty",
        f"{base_url}/en/faculty",
        "https://www.westlake.edu.cn/faculty",
        "https://www.westlake.edu.cn/en/faculty"
    ]

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    print("\n🔍 Trying alternative URLs:")
    print("=" * 50)

    for url in alternative_urls:
        try:
            print(f"🌐 Trying: {url}")
            response = session.get(url, timeout=15)
            print(f"   Status: {response.status_code}")

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Quick check for faculty-like content
                text = soup.get_text().lower()
                faculty_indicators = ['professor', 'research', 'phd', 'university', 'publications']
                score = sum(1 for indicator in faculty_indicators if indicator in text)

                print(f"   Faculty content score: {score}/5")

                if score >= 3:
                    print(f"   ✅ Potential faculty page found!")

                    # Save this page for analysis
                    debug_dir = Path(__file__).parent / 'debug'
                    debug_dir.mkdir(exist_ok=True)

                    filename = url.replace('https://', '').replace('http://', '').replace('/', '_') + '.html'
                    with open(debug_dir / filename, 'w', encoding='utf-8') as f:
                        f.write(soup.prettify())
                    print(f"   💾 Saved to: {filename}")

            time.sleep(1)  # Be respectful

        except Exception as e:
            print(f"   ❌ Error: {e}")

def main():
    print("🐛 Faculty Scraper Debugger")
    print("=" * 50)

    # Debug main faculty page
    success = debug_website_structure()

    if not success:
        print("\n❌ Main page debugging failed")

    # Try alternative URLs
    try_alternative_urls()

    print("\n✅ Debug analysis complete!")
    print("📁 Check the 'debug' folder for saved HTML files")
    print("💡 Review the output to understand the website structure")

if __name__ == "__main__":
    main()