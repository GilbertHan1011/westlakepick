#!/usr/bin/env python3
"""
Analyze individual faculty page structure to understand data extraction
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from pathlib import Path

def analyze_faculty_page(url="https://www.westlake.edu.cn/faculty/wenjie-bian.html"):
    """Analyze the structure of an individual faculty page"""

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    try:
        print(f"🔍 Analyzing faculty page: {url}")
        response = session.get(url, timeout=30)
        print(f"📊 Status Code: {response.status_code}")

        if response.status_code != 200:
            print(f"❌ Failed to fetch page: {response.status_code}")
            return False

        soup = BeautifulSoup(response.content, 'html.parser')

        # Save HTML for inspection
        debug_dir = Path(__file__).parent / 'debug'
        debug_dir.mkdir(exist_ok=True)

        with open(debug_dir / 'individual_faculty_page.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        print(f"💾 HTML saved to: {debug_dir / 'individual_faculty_page.html'}")

        # Extract title
        title = soup.find('title')
        print(f"📖 Page Title: {title.get_text().strip() if title else 'No title'}")

        print("\n🔍 ANALYZING PAGE STRUCTURE:")
        print("=" * 50)

        # Look for main content areas
        main_content = soup.find('main') or soup.find('div', class_=re.compile(r'content|main', re.I))
        if main_content:
            print("✅ Found main content area")
        else:
            print("❌ No main content area found")

        # Extract name information
        print("\n👤 NAME INFORMATION:")
        # Look for Chinese and English names
        chinese_name_pattern = re.compile(r'[\u4e00-\u9fff]+博士|[\u4e00-\u9fff]+教授')
        english_name_pattern = re.compile(r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,?\s*Ph\.?D\.?')

        text_content = soup.get_text()
        chinese_matches = chinese_name_pattern.findall(text_content)
        english_matches = english_name_pattern.findall(text_content)

        print(f"   Chinese names found: {chinese_matches[:3]}")
        print(f"   English names found: {english_matches[:3]}")

        # Extract department and lab information
        print("\n🏫 DEPARTMENT & LAB INFORMATION:")
        dept_keywords = ['生命科学学院', '工学院', '理学院', 'School of', 'Lab', '实验室']
        for keyword in dept_keywords:
            if keyword in text_content:
                # Find context around the keyword
                index = text_content.find(keyword)
                context = text_content[max(0, index-50):index+100]
                print(f"   Found '{keyword}': ...{context}...")

        # Extract research areas
        print("\n🔬 RESEARCH AREAS:")
        research_keywords = ['研究方向', '研究领域', 'Research', '主要研究']
        for keyword in research_keywords:
            if keyword in text_content:
                index = text_content.find(keyword)
                context = text_content[index:index+200]
                print(f"   Found '{keyword}': {context[:100]}...")

        # Extract publications
        print("\n📚 PUBLICATIONS:")
        pub_keywords = ['代表论文', '主要论文', 'Publications', '论文']
        for keyword in pub_keywords:
            if keyword in text_content:
                index = text_content.find(keyword)
                context = text_content[index:index+300]
                print(f"   Found '{keyword}': {context[:150]}...")

        # Look for structured data sections
        print("\n📋 STRUCTURED SECTIONS:")

        # Find all headings
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        print(f"   Found {len(headings)} headings:")
        for i, heading in enumerate(headings[:10]):  # Show first 10
            print(f"     {i+1}. {heading.name}: {heading.get_text().strip()}")

        # Find all paragraphs with class
        paragraphs_with_class = soup.find_all('p', class_=True)
        print(f"\n   Found {len(paragraphs_with_class)} paragraphs with classes:")
        for p in paragraphs_with_class[:5]:  # Show first 5
            classes = p.get('class', [])
            text = p.get_text().strip()[:50]
            print(f"     Classes: {classes} - Text: {text}...")

        # Find all divs with class
        divs_with_class = soup.find_all('div', class_=True)
        print(f"\n   Found {len(divs_with_class)} divs with classes:")
        class_counts = {}
        for div in divs_with_class:
            classes = ' '.join(div.get('class', []))
            class_counts[classes] = class_counts.get(classes, 0) + 1

        for class_name, count in sorted(class_counts.items())[:10]:
            print(f"     {class_name}: {count} occurrences")

        # Extract contact information
        print("\n📧 CONTACT INFORMATION:")
        email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
        emails = email_pattern.findall(text_content)
        print(f"   Emails found: {emails}")

        website_pattern = re.compile(r'https?://[^\s\u4e00-\u9fff]+')
        websites = website_pattern.findall(text_content)
        print(f"   Websites found: {websites[:3]}")

        return True

    except Exception as e:
        print(f"❌ Error analyzing page: {e}")
        return False

def main():
    print("🔍 Faculty Page Structure Analyzer")
    print("=" * 50)

    # Analyze the example page
    success = analyze_faculty_page()

    if success:
        print("\n✅ Analysis complete!")
        print("📁 Check the 'debug' folder for saved HTML")
    else:
        print("\n❌ Analysis failed")

if __name__ == "__main__":
    main()