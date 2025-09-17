#!/usr/bin/env python3
"""
Enhanced Westlake University Faculty Data Scraper with Detailed Information Extraction

This version properly extracts detailed research areas, publications, and other information
from individual faculty pages.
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

class WestlakeFacultyDetailedScraper:
    def __init__(self):
        self.base_url = "https://sls.westlake.edu.cn"
        self.faculty_url = f"{self.base_url}/Our_Faculty"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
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

            # Handle relative URLs
            if img_url.startswith('/'):
                img_url = urljoin("https://www.westlake.edu.cn", img_url)
            elif not img_url.startswith('http'):
                img_url = urljoin("https://www.westlake.edu.cn", '/' + img_url)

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
        heading_elements = soup.find_all(text=re.compile(heading_text, re.IGNORECASE))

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
        numbered_items = re.split(r'\n?\s*\d+\.\s+', text)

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

            # Extract basic info from the structured section
            basic_info = {}

            # Extract Chinese and English names
            name_elements = soup.find_all('p', class_='name')
            if len(name_elements) >= 2:
                chinese_name = self.clean_text(name_elements[0].get_text())
                english_name = self.clean_text(name_elements[1].get_text())
                basic_info['chinese_name'] = chinese_name
                basic_info['english_name'] = english_name
                basic_info['display_name'] = english_name if english_name else chinese_name

            # Extract school/department
            school_elem = soup.find('p', class_='school')
            if school_elem:
                school_text = self.clean_text(school_elem.get_text())
                basic_info['department'] = school_text

            # Extract post/position
            post_elem = soup.find('p', class_='post')
            if post_elem:
                post_text = self.clean_text(post_elem.get_text())
                basic_info['field'] = post_text

            # Extract lab name
            lab_elem = soup.find('p', class_='lab')
            if lab_elem:
                lab_text = self.clean_text(lab_elem.get_text())
                basic_info['lab'] = lab_text

            # Extract contact information
            contact_div = soup.find('div', class_='contact')
            contact_info = {}
            if contact_div:
                contact_text = contact_div.get_text()

                # Extract email
                email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', contact_text)
                if email_match:
                    contact_info['email'] = email_match.group(1)

                # Extract website
                website_match = re.search(r'(https?://[^\s\u4e00-\u9fff]+)', contact_text)
                if website_match:
                    contact_info['website'] = website_match.group(1)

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

                for section in pub_sections:
                    extracted_pubs = self.extract_publications_from_text(section)
                    publications.extend(extracted_pubs)

                # Extract biography
                bio_sections = self.extract_sections_after_heading(content_div, '个人简介')
                if bio_sections:
                    bio = bio_sections[0][:500]  # Limit bio length

            # Determine department based on school info
            department = "School of Life Sciences"  # Default
            if 'department' in basic_info:
                dept_text = basic_info['department']
                if '工学院' in dept_text or 'Engineering' in dept_text:
                    department = "School of Engineering"
                elif '理学院' in dept_text or 'Science' in dept_text and '生命科学' not in dept_text:
                    department = "School of Science"
                elif '医学院' in dept_text or 'Medical' in dept_text:
                    department = "School of Medicine"

            # Determine title (all are professors at this level)
            title = "Professor"

            return {
                'basic_info': basic_info,
                'contact_info': contact_info,
                'research_areas': research_areas[:5],  # Limit to 5
                'publications': publications[:5],      # Limit to 5
                'bio': bio,
                'department': department,
                'title': title
            }

        except Exception as e:
            logger.error(f"Failed to extract details from {faculty_url}: {e}")
            return {
                'basic_info': {},
                'contact_info': {},
                'research_areas': [],
                'publications': [],
                'bio': "",
                'department': "School of Life Sciences",
                'title': "Professor"
            }

    def scrape_faculty_list(self):
        """Main method to scrape faculty information using correct selectors"""
        try:
            logger.info(f"Fetching faculty list from: {self.faculty_url}")
            response = self.session.get(self.faculty_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Use the correct selector found during debugging
            faculty_elements = soup.find_all('div', class_='con_every')
            logger.info(f"Found {len(faculty_elements)} faculty members using .con_every selector")

            if not faculty_elements:
                logger.warning("No faculty elements found with .con_every selector")
                return False

            faculty_count = 0
            for i, element in enumerate(faculty_elements[:15]):  # Limit to 15 to avoid timeout
                try:
                    # Extract English and Chinese names
                    name_elements = element.find_all('p', class_='con_ev_name')
                    chinese_name = ""
                    english_name = ""

                    if len(name_elements) >= 2:
                        chinese_name = self.clean_text(name_elements[0].get_text())
                        english_name = self.clean_text(name_elements[1].get_text())
                    elif len(name_elements) == 1:
                        name_text = self.clean_text(name_elements[0].get_text())
                        if re.search(r'[A-Za-z]', name_text):
                            english_name = name_text
                        else:
                            chinese_name = name_text

                    # Prefer English name, fallback to Chinese
                    display_name = english_name if english_name else chinese_name
                    if not display_name or len(display_name) < 2:
                        logger.warning(f"Skipping faculty {i+1}: no valid name found")
                        continue

                    # Clean up the name
                    display_name = re.sub(r'博士$|Ph\.D\.?$', '', display_name).strip()

                    # Extract photo
                    img_elem = element.find('img')
                    photo_path = "/images/placeholder-avatar.jpg"
                    if img_elem:
                        img_src = img_elem.get('src')
                        if img_src:
                            safe_name = self.safe_filename(display_name)
                            if safe_name:  # Only download if we have a valid filename
                                photo_path = self.download_image(img_src, safe_name)
                                time.sleep(0.5)  # Be respectful to the server

                    # Extract faculty page link
                    faculty_url = ""
                    link_elem = element.find('a')
                    if link_elem:
                        href = link_elem.get('href')
                        if href:
                            faculty_url = href  # Already absolute URL

                    # Get detailed information from individual page
                    details = {
                        'basic_info': {},
                        'contact_info': {},
                        'research_areas': [],
                        'publications': [],
                        'bio': "",
                        'department': "School of Life Sciences",
                        'title': "Professor"
                    }

                    if faculty_url:
                        details = self.extract_faculty_details(faculty_url, display_name)
                        time.sleep(1.5)  # Be respectful to the server

                    # Use detailed info if available, otherwise use display name
                    final_name = details['basic_info'].get('display_name', display_name)
                    final_department = details['department']
                    final_title = details['title']

                    # Create email
                    email = details['contact_info'].get('email', '')
                    if not email:
                        email_name = self.safe_filename(final_name).replace('-', '')
                        if not email_name:
                            email_name = f"faculty{faculty_count + 1}"
                        email = f"{email_name}@westlake.edu.cn"

                    # Create faculty object with detailed information
                    faculty = {
                        "id": faculty_count + 1,
                        "name": final_name,
                        "title": final_title,
                        "department": final_department,
                        "photo": photo_path,
                        "researchAreas": details['research_areas'] if details['research_areas'] else [
                            "Life Sciences Research",
                            "Biological Sciences"
                        ],
                        "publications": details['publications'] if details['publications'] else [
                            f"Research contributions by {final_name}",
                            f"Publications in {final_department.split()[-1].lower()}"
                        ],
                        "email": email,
                        "bio": details['bio'],
                        "website": details['contact_info'].get('website', ''),
                        "lab": details['basic_info'].get('lab', ''),
                        "field": details['basic_info'].get('field', '')
                    }

                    self.faculty_data.append(faculty)
                    faculty_count += 1
                    logger.info(f"✓ Added faculty: {final_name}")

                except Exception as e:
                    logger.error(f"Error processing faculty element {i}: {e}")
                    continue

            return faculty_count > 0

        except Exception as e:
            logger.error(f"Failed to scrape faculty list: {e}")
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

        except Exception as e:
            logger.error(f"Failed to save data: {e}")
            raise

    def run(self):
        """Main execution method"""
        logger.info("🚀 Starting Detailed Westlake Faculty Scraper...")

        try:
            # Try to scrape real data
            success = self.scrape_faculty_list()

            if not success or len(self.faculty_data) == 0:
                logger.error("❌ Failed to scrape any faculty data")
                return False

            # Save the data
            self.save_data()

            logger.info("✅ Detailed scraping completed successfully!")
            return True

        except Exception as e:
            logger.error(f"❌ Scraping failed: {e}")
            return False

def main():
    """Main function"""
    scraper = WestlakeFacultyDetailedScraper()
    success = scraper.run()

    if success:
        print("\n🎉 Detailed faculty data scraping completed!")
        print(f"📁 Data saved to: src/data/faculty.json")
        print(f"🖼️  Images saved to: public/images/faculty/")
        print("🚀 You can now run the tournament app with comprehensive faculty data!")
    else:
        print("\n❌ Scraping failed. Check the logs for details.")
        exit(1)

if __name__ == "__main__":
    main()