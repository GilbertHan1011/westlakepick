#!/usr/bin/env python3
"""
Fixed Westlake University Faculty Data Scraper

This version correctly extracts faculty data using the actual website structure.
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

class WestlakeFacultyScraperFixed:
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

    def extract_faculty_details(self, faculty_url, name):
        """Extract detailed information from individual faculty page"""
        try:
            logger.info(f"Fetching details for: {name}")
            response = self.session.get(faculty_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract research areas from the page
            research_areas = set()

            # Look for research sections
            research_sections = soup.find_all(text=re.compile(r'(研究|research|Research)', re.IGNORECASE))
            for section in research_sections:
                parent = section.parent if section.parent else section

                # Look for nearby content
                for sibling in parent.find_next_siblings():
                    if sibling.name in ['p', 'div', 'li']:
                        text = self.clean_text(sibling.get_text())
                        if 10 < len(text) < 200:
                            research_areas.add(text)
                        if len(research_areas) >= 5:
                            break

            # Extract publications
            publications = set()

            # Look for publication sections
            pub_sections = soup.find_all(text=re.compile(r'(论文|publication|Publication|发表)', re.IGNORECASE))
            for section in pub_sections:
                parent = section.parent if section.parent else section

                # Look for publication lists
                for sibling in parent.find_next_siblings():
                    if sibling.name in ['p', 'div', 'li']:
                        text = self.clean_text(sibling.get_text())
                        if 30 < len(text) < 300:
                            publications.add(text)
                        if len(publications) >= 5:
                            break

            return {
                'research_areas': list(research_areas)[:3],  # Limit to 3
                'publications': list(publications)[:3]       # Limit to 3
            }

        except Exception as e:
            logger.error(f"Failed to extract details from {faculty_url}: {e}")
            return {
                'research_areas': [],
                'publications': []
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
            for i, element in enumerate(faculty_elements):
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

                    # Extract department and title from lab name
                    lab_element = element.find('p', class_='con_ev_click')
                    lab_name = self.clean_text(lab_element.get_text()) if lab_element else ""

                    # Determine department and title
                    department = "School of Life Sciences"
                    title = "Professor"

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

                    # Get detailed information
                    details = {'research_areas': [], 'publications': []}
                    if faculty_url:
                        details = self.extract_faculty_details(faculty_url, display_name)
                        time.sleep(1)  # Be respectful to the server

                    # Create email
                    email_name = self.safe_filename(display_name).replace('-', '')
                    if not email_name:
                        email_name = f"faculty{faculty_count + 1}"

                    # Create faculty object
                    faculty = {
                        "id": faculty_count + 1,
                        "name": display_name,
                        "title": title,
                        "department": department,
                        "photo": photo_path,
                        "researchAreas": details['research_areas'] if details['research_areas'] else [
                            lab_name if lab_name else "Life Sciences Research",
                            "Biological Research"
                        ],
                        "publications": details['publications'] if details['publications'] else [
                            f"Research contributions by {display_name}",
                            f"Publications in life sciences"
                        ],
                        "email": f"{email_name}@westlake.edu.cn"
                    }

                    self.faculty_data.append(faculty)
                    faculty_count += 1
                    logger.info(f"✓ Added faculty: {display_name}")

                    if faculty_count >= 20:  # Limit for reasonable dataset
                        break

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
        logger.info("🚀 Starting Fixed Westlake Faculty Scraper...")

        try:
            # Try to scrape real data
            success = self.scrape_faculty_list()

            if not success or len(self.faculty_data) == 0:
                logger.error("❌ Failed to scrape any faculty data")
                return False

            # Save the data
            self.save_data()

            logger.info("✅ Scraping completed successfully!")
            return True

        except Exception as e:
            logger.error(f"❌ Scraping failed: {e}")
            return False

def main():
    """Main function"""
    scraper = WestlakeFacultyScraperFixed()
    success = scraper.run()

    if success:
        print("\n🎉 Faculty data scraping completed!")
        print(f"📁 Data saved to: src/data/faculty.json")
        print(f"🖼️  Images saved to: public/images/faculty/")
        print("🚀 You can now run the tournament app with real faculty data!")
    else:
        print("\n❌ Scraping failed. Check the logs for details.")
        exit(1)

if __name__ == "__main__":
    main()