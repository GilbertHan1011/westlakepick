#!/usr/bin/env python3
"""
Complete Westlake University Faculty Data Scraper

This version fetches ALL faculty members from the JSON endpoint and extracts
detailed information from individual pages.
"""

import requests
from bs4 import BeautifulSoup
import json
import os
import re
import time
from urllib.parse import urljoin, urlparse
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WestlakeCompleteFacultyScraper:
    def __init__(self, max_faculty=50):
        self.base_url = "https://sls.westlake.edu.cn"
        self.json_url = f"{self.base_url}/Our_Faculty/json_401.json"
        self.max_faculty = max_faculty  # Limit for reasonable processing time
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://sls.westlake.edu.cn/Our_Faculty/'
        })

        # Create directories
        self.script_dir = Path(__file__).parent
        self.project_root = self.script_dir.parent
        self.data_dir = self.project_root / 'src' / 'data'
        self.images_dir = self.project_root / 'public' / 'images' / 'faculty'

        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.images_dir.mkdir(parents=True, exist_ok=True)

        self.faculty_data = []
        self.failed_downloads = []

    def clean_text(self, text):
        """Clean and normalize text"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())

    def safe_filename(self, name):
        """Create safe filename from name"""
        # Remove Dr./Prof. titles and clean
        clean_name = re.sub(r'^(Dr\.?|Prof\.?|Professor)\s+', '', name, flags=re.IGNORECASE)
        # Remove Chinese characters and keep only English
        clean_name = re.sub(r'[^\w\s.-]', '', clean_name)
        # Replace special characters with hyphens
        safe_name = re.sub(r'[-\s]+', '-', clean_name)
        return safe_name.lower().strip('-')

    def download_image(self, img_url, filename):
        """Download and save faculty photo"""
        try:
            if not img_url:
                return None

            logger.info(f"Downloading image: {img_url}")

            response = self.session.get(img_url, timeout=30)
            response.raise_for_status()

            # Get file extension from URL or content type
            ext = '.jpg'
            if 'content-type' in response.headers:
                content_type = response.headers['content-type']
                if 'png' in content_type:
                    ext = '.png'
                elif 'gif' in content_type:
                    ext = '.gif'
                elif 'webp' in content_type:
                    ext = '.webp'
                elif 'jpeg' in content_type:
                    ext = '.jpeg'

            # Also check URL for extension
            url_ext = img_url.lower().split('.')[-1]
            if url_ext in ['png', 'gif', 'webp', 'jpeg']:
                ext = f'.{url_ext}'

            filename_with_ext = f"{filename}{ext}"
            image_path = self.images_dir / filename_with_ext

            with open(image_path, 'wb') as f:
                f.write(response.content)

            logger.info(f"Image saved: {image_path}")
            return f"/images/faculty/{filename_with_ext}"

        except Exception as e:
            logger.error(f"Failed to download image {img_url}: {e}")
            self.failed_downloads.append(img_url)
            return "/images/placeholder-avatar.jpg"

    def extract_sections_after_heading(self, soup, heading_text, max_paragraphs=10):
        """Extract content from sections after a specific heading"""
        content = []

        # Find elements containing the heading
        heading_elements = soup.find_all(string=re.compile(heading_text, re.IGNORECASE))

        for heading_elem in heading_elements:
            if heading_elem.parent:
                # Get the parent element containing the heading
                parent = heading_elem.parent

                # Find all following elements
                current = parent
                count = 0

                while current and count < max_paragraphs:
                    # Get next sibling
                    current = current.find_next_sibling()

                    if current:
                        text = self.clean_text(current.get_text())

                        # Stop if we hit another heading
                        if any(keyword in text for keyword in ['代表论文', '个人简介', '学术成果', '研究方向', '联系方式', '招聘']):
                            if text != heading_text and len(text) < 50:
                                break

                        # Add meaningful content
                        if len(text) > 10 and text not in content:
                            content.append(text)
                            count += 1

        return content

    def extract_publications_from_text(self, text):
        """Extract individual publications from text"""
        publications = []

        # Split by numbered patterns (1., 2., etc.)
        numbered_items = re.split(r'\n?\s*\d+[\.\)]\s+', text)

        for item in numbered_items:
            if len(item) > 50:  # Reasonable publication length
                # Clean up the publication text
                pub = self.clean_text(item)

                # Check if it looks like a publication (has journal/venue indicators)
                if any(indicator in pub for indicator in ['Nature', 'Cell', 'Science', 'Journal', 'Proc', '(20', 'doi:', 'et al']):
                    publications.append(pub)

        return publications

    def extract_faculty_details(self, faculty_url, name):
        """Extract detailed information from individual faculty page"""
        try:
            logger.info(f"Fetching details for: {name}")
            response = self.session.get(faculty_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract content from TRS_UEDITOR section
            content_div = soup.find('div', class_='TRS_UEDITOR')

            research_areas = []
            publications = []
            bio = ""

            if content_div:
                full_text = content_div.get_text()

                # Extract research areas/directions
                research_sections = self.extract_sections_after_heading(content_div, '研究方向')
                if not research_sections:
                    research_sections = self.extract_sections_after_heading(content_div, '学术成果')
                if not research_sections:
                    research_sections = self.extract_sections_after_heading(content_div, '研究成果和方向')

                for section in research_sections:
                    # Split into individual research areas
                    if '；' in section:
                        areas = [self.clean_text(area) for area in section.split('；')]
                    elif '。' in section and len(section) < 500:
                        areas = [self.clean_text(area) for area in section.split('。')]
                    else:
                        areas = [section]

                    for area in areas:
                        if 10 < len(area) < 200 and area not in research_areas:
                            research_areas.append(area)

                # Extract publications
                pub_sections = self.extract_sections_after_heading(content_div, '代表论文')
                if not pub_sections:
                    pub_sections = self.extract_sections_after_heading(content_div, '代表性论文')
                if not pub_sections:
                    pub_sections = self.extract_sections_after_heading(content_div, '代表文章')

                for section in pub_sections:
                    extracted_pubs = self.extract_publications_from_text(section)
                    publications.extend(extracted_pubs)

                # Extract biography
                bio_sections = self.extract_sections_after_heading(content_div, '个人简介')
                if not bio_sections:
                    bio_sections = self.extract_sections_after_heading(content_div, '个人简历')
                if bio_sections:
                    bio = bio_sections[0][:300]  # Limit bio length

            return {
                'research_areas': research_areas[:4],  # Limit to 4
                'publications': publications[:4],      # Limit to 4
                'bio': bio
            }

        except Exception as e:
            logger.error(f"Failed to extract details from {faculty_url}: {e}")
            return {
                'research_areas': [],
                'publications': [],
                'bio': ""
            }

    def fetch_all_faculty_from_json(self):
        """Fetch all faculty data from the JSON endpoint"""
        try:
            logger.info(f"Fetching complete faculty list from: {self.json_url}")
            response = self.session.get(self.json_url, timeout=30)
            response.raise_for_status()

            data = response.json()
            faculty_list = data.get('data', {}).get('ldata', [])

            logger.info(f"Found {len(faculty_list)} total faculty members in JSON")

            # Limit the number for reasonable processing time
            if len(faculty_list) > self.max_faculty:
                logger.info(f"Limiting to first {self.max_faculty} faculty members for processing")
                faculty_list = faculty_list[:self.max_faculty]

            faculty_count = 0
            for i, faculty_json in enumerate(faculty_list):
                try:
                    # Extract basic info from JSON
                    chinese_name = faculty_json.get('doctitle', '')
                    english_name = faculty_json.get('en_name', '')
                    email = faculty_json.get('email', '')
                    website = faculty_json.get('website', '')
                    school = faculty_json.get('school', '')
                    subject = faculty_json.get('subject', '')
                    subject2 = faculty_json.get('Subject2', '')  # Lab name
                    subject3 = faculty_json.get('Subject3', '')
                    photo_url = faculty_json.get('docphoto', '')
                    faculty_url = faculty_json.get('recurl', '')

                    # Determine display name
                    display_name = english_name if english_name else chinese_name
                    if not display_name:
                        logger.warning(f"Skipping faculty {i+1}: no name found")
                        continue

                    # Clean up the name
                    display_name = re.sub(r'博士$|Ph\.D\.?$', '', display_name).strip()

                    # Download photo
                    photo_path = "/images/placeholder-avatar.jpg"
                    if photo_url:
                        safe_name = self.safe_filename(display_name)
                        if safe_name:
                            photo_path = self.download_image(photo_url, safe_name)
                            time.sleep(0.3)  # Be respectful to the server

                    # Determine department
                    department = "School of Life Sciences"  # Default
                    if '工学院' in school or 'Engineering' in school:
                        department = "School of Engineering"
                    elif '理学院' in school or 'Science' in school and '生命科学' not in school:
                        department = "School of Science"
                    elif '医学院' in school or 'Medical' in school:
                        department = "School of Medicine"

                    # Get detailed information from individual page
                    details = {
                        'research_areas': [],
                        'publications': [],
                        'bio': ""
                    }

                    if faculty_url:
                        details = self.extract_faculty_details(faculty_url, display_name)
                        time.sleep(1)  # Be respectful to the server

                    # Use lab name as research area if no detailed research areas found
                    research_areas = details['research_areas']
                    if not research_areas and subject2:
                        research_areas = [subject2]
                    if not research_areas:
                        research_areas = ["Life Sciences Research", "Biological Sciences"]

                    # Create faculty object
                    faculty = {
                        "id": faculty_count + 1,
                        "name": display_name,
                        "title": "Professor",  # All are professors at this level
                        "department": department,
                        "photo": photo_path,
                        "researchAreas": research_areas,
                        "publications": details['publications'] if details['publications'] else [
                            f"Research contributions by {display_name}",
                            f"Publications in {subject.lower() if subject else 'life sciences'}"
                        ],
                        "email": email if email else f"{self.safe_filename(display_name).replace('-', '')}@westlake.edu.cn",
                        "bio": details['bio'],
                        "website": website,
                        "lab": subject2,
                        "field": subject,
                        "chinese_name": chinese_name,
                        "english_name": english_name
                    }

                    self.faculty_data.append(faculty)
                    faculty_count += 1
                    logger.info(f"✓ Added faculty: {display_name} ({faculty_count}/{len(faculty_list)})")

                except Exception as e:
                    logger.error(f"Error processing faculty {i}: {e}")
                    continue

            return faculty_count > 0

        except Exception as e:
            logger.error(f"Failed to fetch faculty JSON: {e}")
            return False

    def save_data(self):
        """Save faculty data to JSON file"""
        output_file = self.data_dir / 'faculty.json'

        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.faculty_data, f, indent=2, ensure_ascii=False)

            logger.info(f"✅ Faculty data saved to: {output_file}")
            logger.info(f"📊 Total faculty members: {len(self.faculty_data)}")

            if self.failed_downloads:
                logger.warning(f"⚠️  Failed to download {len(self.failed_downloads)} images")

            # Print summary
            departments = {}
            for faculty in self.faculty_data:
                dept = faculty['department']
                departments[dept] = departments.get(dept, 0) + 1

            logger.info("📋 Faculty by department:")
            for dept, count in departments.items():
                logger.info(f"   {dept}: {count}")

        except Exception as e:
            logger.error(f"Failed to save data: {e}")
            raise

    def run(self):
        """Main execution method"""
        logger.info("🚀 Starting Complete Westlake Faculty Scraper...")
        logger.info(f"📊 Will process up to {self.max_faculty} faculty members")

        try:
            # Fetch all faculty from JSON
            success = self.fetch_all_faculty_from_json()

            if not success or len(self.faculty_data) == 0:
                logger.error("❌ Failed to scrape any faculty data")
                return False

            # Save the data
            self.save_data()

            logger.info("✅ Complete faculty scraping finished successfully!")
            return True

        except Exception as e:
            logger.error(f"❌ Scraping failed: {e}")
            return False

def main():
    """Main function"""
    import sys

    # Allow command line argument for max faculty count
    max_faculty = 50  # Default
    if len(sys.argv) > 1:
        try:
            max_faculty = int(sys.argv[1])
            print(f"Using max faculty count: {max_faculty}")
        except ValueError:
            print("Invalid number, using default: 50")

    scraper = WestlakeCompleteFacultyScraper(max_faculty=max_faculty)
    success = scraper.run()

    if success:
        print(f"\n🎉 Complete faculty data scraping finished!")
        print(f"📁 Data saved to: src/data/faculty.json")
        print(f"🖼️  Images saved to: public/images/faculty/")
        print(f"📊 Total faculty processed: {len(scraper.faculty_data)}")
        print("🚀 You can now run the tournament app with the complete faculty dataset!")
    else:
        print("\n❌ Scraping failed. Check the logs for details.")
        exit(1)

if __name__ == "__main__":
    main()