#!/usr/bin/env python3
"""
Data verification script for faculty.json

Validates the structure and content of the scraped faculty data.
"""

import json
import os
from pathlib import Path

def verify_faculty_data():
    """Verify the faculty.json file structure and content"""

    script_dir = Path(__file__).parent
    data_file = script_dir.parent / 'src' / 'data' / 'faculty.json'

    print("🔍 Verifying faculty data...")

    # Check if file exists
    if not data_file.exists():
        print("❌ faculty.json not found!")
        return False

    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            faculty_data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON format: {e}")
        return False

    # Verify data structure
    if not isinstance(faculty_data, list):
        print("❌ Faculty data should be an array")
        return False

    print(f"📊 Found {len(faculty_data)} faculty members")

    required_fields = ['id', 'name', 'title', 'department', 'photo', 'researchAreas', 'publications', 'email']

    for i, faculty in enumerate(faculty_data):
        # Check required fields
        for field in required_fields:
            if field not in faculty:
                print(f"❌ Faculty {i+1} missing field: {field}")
                return False

        # Validate field types
        if not isinstance(faculty['id'], int):
            print(f"❌ Faculty {i+1}: 'id' should be integer")
            return False

        if not isinstance(faculty['researchAreas'], list):
            print(f"❌ Faculty {i+1}: 'researchAreas' should be array")
            return False

        if not isinstance(faculty['publications'], list):
            print(f"❌ Faculty {i+1}: 'publications' should be array")
            return False

        # Validate content
        if len(faculty['name']) < 3:
            print(f"❌ Faculty {i+1}: name too short")
            return False

        if len(faculty['researchAreas']) == 0:
            print(f"⚠️  Faculty {i+1}: no research areas")

        if len(faculty['publications']) == 0:
            print(f"⚠️  Faculty {i+1}: no publications")

    # Check for duplicate IDs
    ids = [f['id'] for f in faculty_data]
    if len(ids) != len(set(ids)):
        print("❌ Duplicate faculty IDs found")
        return False

    # Display summary
    print("\n📋 Data Summary:")
    print(f"   Total faculty: {len(faculty_data)}")

    departments = {}
    titles = {}

    for faculty in faculty_data:
        dept = faculty['department']
        title = faculty['title']

        departments[dept] = departments.get(dept, 0) + 1
        titles[title] = titles.get(title, 0) + 1

    print("\n🏫 By Department:")
    for dept, count in departments.items():
        print(f"   {dept}: {count}")

    print("\n👥 By Title:")
    for title, count in titles.items():
        print(f"   {title}: {count}")

    print("\n✅ Faculty data verification completed successfully!")
    return True

if __name__ == "__main__":
    success = verify_faculty_data()
    exit(0 if success else 1)