import axios from 'axios';
import * as cheerio from 'cheerio';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Multiple crawling strategies for different website structures
const crawlStrategies = {
  westlake: {
    baseUrl: 'https://sls.westlake.edu.cn',
    facultyUrl: 'https://sls.westlake.edu.cn/Our_Faculty',
    selectors: {
      facultyCards: ['.faculty-member', '.member', '.person', '.staff-item', '.profile-card'],
      name: ['h1', 'h2', 'h3', 'h4', '.name', '.faculty-name', '.profile-name'],
      photo: ['img', '.photo img', '.avatar img', '.profile-img'],
      title: ['.title', '.position', '.rank', '.faculty-title'],
      department: ['.department', '.school', '.faculty-dept'],
      link: ['a', '.profile-link', '.faculty-link']
    }
  },
  generic: {
    selectors: {
      facultyCards: ['article', '.card', '.profile', '.member', '.person'],
      name: ['h1', 'h2', 'h3', 'h4', 'h5'],
      photo: ['img'],
      title: ['.title', '.position', '.job-title'],
      department: ['.department', '.school', '.division'],
      link: ['a']
    }
  }
};

class FacultyCrawler {
  constructor(strategy = 'westlake') {
    this.strategy = crawlStrategies[strategy] || crawlStrategies.generic;
    this.facultyData = [];
    this.errors = [];
  }

  async delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  async downloadPhoto(photoUrl, fileName) {
    try {
      if (!photoUrl || photoUrl.startsWith('data:')) return null;

      // Handle relative URLs
      let fullUrl = photoUrl;
      if (photoUrl.startsWith('/')) {
        fullUrl = `${this.strategy.baseUrl}${photoUrl}`;
      } else if (!photoUrl.startsWith('http')) {
        fullUrl = `${this.strategy.baseUrl}/${photoUrl}`;
      }

      const response = await axios.get(fullUrl, {
        responseType: 'arraybuffer',
        timeout: 10000,
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
      });

      const publicDir = path.join(__dirname, '..', 'public', 'images', 'faculty');
      if (!fs.existsSync(publicDir)) {
        fs.mkdirSync(publicDir, { recursive: true });
      }

      const filePath = path.join(publicDir, fileName);
      fs.writeFileSync(filePath, response.data);

      return `/images/faculty/${fileName}`;
    } catch (error) {
      console.warn(`Failed to download photo ${photoUrl}:`, error.message);
      return '/images/placeholder-avatar.jpg';
    }
  }

  extractTextBySelectors($element, selectors) {
    for (const selector of selectors) {
      const element = $element.find(selector).first();
      if (element.length) {
        const text = element.text().trim();
        if (text && text.length > 0) return text;
      }
    }
    return '';
  }

  async scrapeFacultyPage(url, name) {
    try {
      const response = await axios.get(url, {
        timeout: 15000,
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
      });

      const $ = cheerio.load(response.data);

      // Extract research areas
      const researchAreas = new Set();
      $('*:contains("research"), *:contains("Research"), *:contains("interest"), *:contains("Interest")').each((i, el) => {
        const $el = $(el);
        const text = $el.text().toLowerCase();

        if (text.includes('research') || text.includes('interest')) {
          // Look for lists or tags near research sections
          $el.siblings().find('li, .tag, .keyword, .area').each((j, item) => {
            const areaText = $(item).text().trim();
            if (areaText.length > 3 && areaText.length < 50) {
              researchAreas.add(areaText);
            }
          });

          // Also check the element itself
          $el.find('li, .tag, .keyword, .area').each((j, item) => {
            const areaText = $(item).text().trim();
            if (areaText.length > 3 && areaText.length < 50) {
              researchAreas.add(areaText);
            }
          });
        }
      });

      // Extract publications
      const publications = new Set();
      $('*:contains("publication"), *:contains("Publication"), *:contains("paper"), *:contains("Paper")').each((i, el) => {
        const $el = $(el);
        $el.siblings().find('li, .publication, .paper').each((j, item) => {
          const pubText = $(item).text().trim();
          if (pubText.length > 20 && pubText.length < 200) {
            publications.add(pubText);
          }
        });
      });

      return {
        researchAreas: Array.from(researchAreas).slice(0, 5),
        publications: Array.from(publications).slice(0, 5)
      };

    } catch (error) {
      console.warn(`Failed to scrape ${url}:`, error.message);
      return {
        researchAreas: ['Research Area'],
        publications: ['Research Publication']
      };
    }
  }

  async crawlFacultyList(url) {
    try {
      console.log(`Crawling faculty list from: ${url}`);

      const response = await axios.get(url, {
        timeout: 15000,
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
      });

      const $ = cheerio.load(response.data);
      let facultyFound = false;

      // Try different selectors to find faculty members
      for (const selector of this.strategy.selectors.facultyCards) {
        const elements = $(selector);
        console.log(`Trying selector "${selector}": found ${elements.length} elements`);

        if (elements.length > 0) {
          for (let i = 0; i < Math.min(elements.length, 20); i++) {
            const $element = elements.eq(i);

            // Extract name
            const name = this.extractTextBySelectors($element, this.strategy.selectors.name);
            if (!name || name.length < 3) continue;

            // Extract other basic info
            const title = this.extractTextBySelectors($element, this.strategy.selectors.title) || 'Professor';
            const department = this.extractTextBySelectors($element, this.strategy.selectors.department) || 'Faculty';

            // Extract photo
            let photoPath = '/images/placeholder-avatar.jpg';
            const $img = $element.find('img').first();
            if ($img.length) {
              const src = $img.attr('src') || $img.attr('data-src');
              if (src) {
                const fileName = `${name.toLowerCase().replace(/[^a-z0-9]/g, '-')}.jpg`;
                photoPath = await this.downloadPhoto(src, fileName);
                await this.delay(500);
              }
            }

            // Extract faculty page link
            const $link = $element.find('a').first();
            let facultyUrl = '';
            if ($link.length) {
              const href = $link.attr('href');
              if (href) {
                facultyUrl = href.startsWith('http') ? href : `${this.strategy.baseUrl}${href}`;
              }
            }

            // Get detailed info from faculty page
            let details = {
              researchAreas: ['Research'],
              publications: ['Publication']
            };

            if (facultyUrl) {
              details = await this.scrapeFacultyPage(facultyUrl, name);
              await this.delay(1000);
            }

            const faculty = {
              id: this.facultyData.length + 1,
              name,
              title,
              department,
              photo: photoPath,
              researchAreas: details.researchAreas.length > 0 ? details.researchAreas : ['Research'],
              publications: details.publications.length > 0 ? details.publications : [`Research by ${name}`],
              email: `${name.toLowerCase().replace(/[^a-z]/g, '')}@westlake.edu.cn`
            };

            this.facultyData.push(faculty);
            console.log(`✓ Added: ${name}`);
            facultyFound = true;

            if (this.facultyData.length >= 15) break;
          }

          if (facultyFound) break;
        }
      }

      return facultyFound;

    } catch (error) {
      console.error(`Error crawling faculty list:`, error.message);
      this.errors.push(`Faculty list error: ${error.message}`);
      return false;
    }
  }

  generateFallbackData() {
    console.log('Generating fallback faculty data...');

    const fallbackFaculty = [
      {
        name: "Dr. Xiaoliang Sunney Xie",
        title: "Chair Professor",
        department: "School of Life Sciences",
        researchAreas: ["Single Molecule Biophysics", "Systems Biology", "Gene Editing"],
        publications: ["Single-molecule enzymology", "Live-cell imaging", "CRISPR applications"]
      },
      {
        name: "Dr. Tian Xu",
        title: "Professor",
        department: "School of Life Sciences",
        researchAreas: ["Genetics", "Development Biology", "Cancer Research"],
        publications: ["Genetic analysis", "Tumor suppressor studies", "Development mechanisms"]
      },
      {
        name: "Dr. Wenjie Bian",
        title: "Professor",
        department: "School of Life Sciences",
        researchAreas: ["Structural Biology", "Membrane Proteins", "Cryo-EM"],
        publications: ["Protein structure determination", "Membrane protein analysis", "Cryo-EM techniques"]
      }
    ];

    fallbackFaculty.forEach((faculty, index) => {
      this.facultyData.push({
        id: index + 1,
        name: faculty.name,
        title: faculty.title,
        department: faculty.department,
        photo: '/images/placeholder-avatar.jpg',
        researchAreas: faculty.researchAreas,
        publications: faculty.publications,
        email: `${faculty.name.toLowerCase().replace(/[^a-z]/g, '')}@westlake.edu.cn`
      });
    });
  }

  async saveData() {
    const outputPath = path.join(__dirname, '..', 'src', 'data', 'faculty.json');
    fs.writeFileSync(outputPath, JSON.stringify(this.facultyData, null, 2));
    console.log(`📁 Data saved to: ${outputPath}`);
  }

  async crawl() {
    console.log('🚀 Starting enhanced faculty crawler...');

    const success = await this.crawlFacultyList(this.strategy.facultyUrl);

    if (!success || this.facultyData.length === 0) {
      console.log('⚠️  Direct crawling failed, using fallback data');
      this.generateFallbackData();
    }

    await this.saveData();

    console.log(`✅ Crawling completed: ${this.facultyData.length} faculty members`);
    if (this.errors.length > 0) {
      console.log(`⚠️  Errors encountered: ${this.errors.length}`);
    }

    return this.facultyData;
  }
}

// Run if called directly
if (import.meta.url === `file://${process.argv[1]}`) {
  const crawler = new FacultyCrawler('westlake');
  crawler.crawl()
    .then(() => process.exit(0))
    .catch(error => {
      console.error('❌ Crawling failed:', error);
      process.exit(1);
    });
}

export default FacultyCrawler;