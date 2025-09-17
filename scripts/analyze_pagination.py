#!/usr/bin/env python3
"""
Analyze the pagination system and AJAX endpoints for faculty data
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from pathlib import Path

def analyze_pagination():
    """Analyze the pagination system and find AJAX endpoints"""

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    faculty_url = "https://sls.westlake.edu.cn/Our_Faculty"

    try:
        print(f"🔍 Analyzing pagination system: {faculty_url}")
        response = session.get(faculty_url, timeout=30)
        print(f"📊 Status Code: {response.status_code}")

        if response.status_code != 200:
            print(f"❌ Failed to fetch page: {response.status_code}")
            return False

        soup = BeautifulSoup(response.content, 'html.parser')

        print("\n🔍 SEARCHING FOR PAGINATION ELEMENTS:")
        print("=" * 50)

        # Look for JavaScript functions
        scripts = soup.find_all('script')
        print(f"📜 Found {len(scripts)} script tags")

        for i, script in enumerate(scripts):
            script_content = script.get_text()

            # Look for get_data function
            if 'get_data' in script_content:
                print(f"\n✅ Found get_data function in script {i+1}:")
                # Extract the function
                get_data_match = re.search(r'function get_data.*?(?=function|\n\s*$)', script_content, re.DOTALL)
                if get_data_match:
                    print("Function content:")
                    print(get_data_match.group(0)[:500] + "...")

            # Look for AJAX calls or URLs
            if any(keyword in script_content.lower() for keyword in ['ajax', 'fetch', '$.post', '$.get', 'xhr']):
                print(f"\n🌐 Found AJAX code in script {i+1}:")
                lines = script_content.split('\n')
                for line_num, line in enumerate(lines):
                    if any(keyword in line.lower() for keyword in ['ajax', 'fetch', '$.post', '$.get', 'xhr']):
                        print(f"   Line {line_num}: {line.strip()}")

        # Look for data attributes and onclick handlers
        print(f"\n🔍 SEARCHING FOR ONCLICK HANDLERS:")
        elements_with_onclick = soup.find_all(attrs={"onclick": True})
        print(f"Found {len(elements_with_onclick)} elements with onclick")

        for elem in elements_with_onclick:
            onclick = elem.get('onclick')
            if 'get_data' in onclick:
                print(f"✅ Found get_data onclick: {onclick}")
                print(f"   Element: {elem.name} with classes: {elem.get('class', [])}")

        # Look for pagination controls
        print(f"\n🔍 SEARCHING FOR PAGINATION CONTROLS:")
        pagination_keywords = ['page', 'next', 'more', 'load', '下一页', '更多', '加载']

        for keyword in pagination_keywords:
            elements = soup.find_all(text=re.compile(keyword, re.IGNORECASE))
            if elements:
                print(f"Found '{keyword}' in {len(elements)} elements")
                for elem in elements[:3]:  # Show first 3
                    if elem.parent:
                        print(f"   {elem.parent.name}: {elem.strip()}")

        # Look for data parameters
        print(f"\n🔍 SEARCHING FOR DATA PARAMETERS:")

        # Look for numeric patterns that might be IDs or pagination params
        text_content = soup.get_text()
        number_patterns = re.findall(r'get_data\(\s*(\d+)\s*,\s*[\'"](\d+)[\'"]', text_content)
        if number_patterns:
            print("Found get_data patterns:")
            for pattern in number_patterns:
                print(f"   get_data({pattern[0]}, '{pattern[1]}')")

        # Try to find the AJAX endpoint by looking at form actions or data attributes
        print(f"\n🔍 SEARCHING FOR POSSIBLE ENDPOINTS:")

        forms = soup.find_all('form')
        for form in forms:
            action = form.get('action')
            if action:
                print(f"Form action: {action}")

        # Look for any URLs in the JavaScript
        for script in scripts:
            script_content = script.get_text()
            url_patterns = re.findall(r'[\'"]([^\'\"]*(?:php|asp|jsp|do|action)[^\'\"]*)[\'"]', script_content)
            for url in url_patterns:
                if url and len(url) > 5:
                    print(f"Potential endpoint: {url}")

        return True

    except Exception as e:
        print(f"❌ Error analyzing pagination: {e}")
        return False

def test_ajax_endpoint():
    """Test potential AJAX endpoints"""

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://sls.westlake.edu.cn/Our_Faculty/',
        'X-Requested-With': 'XMLHttpRequest'
    })

    # Common AJAX endpoints to try
    base_url = "https://sls.westlake.edu.cn"
    potential_endpoints = [
        "/Our_Faculty/ajax.php",
        "/Our_Faculty/get_data.php",
        "/ajax/faculty.php",
        "/ajax/get_faculty.php",
        "/faculty/ajax.php",
        "/inc/ajax.php",
        "/ajax.php",
        "/get_data.php"
    ]

    print(f"\n🧪 TESTING AJAX ENDPOINTS:")
    print("=" * 50)

    for endpoint in potential_endpoints:
        try:
            url = base_url + endpoint
            print(f"Testing: {url}")

            # Try with common parameters
            params = {
                'page': '0',
                'limit': '72',
                'type': '0'
            }

            response = session.get(url, params=params, timeout=10)
            print(f"   Status: {response.status_code}")

            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                print(f"   Content-Type: {content_type}")
                print(f"   Content length: {len(response.content)}")

                if 'json' in content_type.lower():
                    try:
                        data = response.json()
                        print(f"   JSON keys: {list(data.keys()) if isinstance(data, dict) else 'Array'}")
                    except:
                        print("   Invalid JSON")
                else:
                    preview = response.text[:200].replace('\n', ' ')
                    print(f"   Content preview: {preview}...")

        except Exception as e:
            print(f"   Error: {e}")

def main():
    print("🔍 Faculty Pagination Analyzer")
    print("=" * 50)

    # Analyze pagination system
    analyze_pagination()

    # Test AJAX endpoints
    test_ajax_endpoint()

    print("\n✅ Pagination analysis complete!")

if __name__ == "__main__":
    main()