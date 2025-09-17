# Faculty Data Crawler

This project includes a web crawler to fetch faculty information from the Westlake University website.

## Usage

### Basic Crawler
```bash
npm run crawl
```

### Enhanced Crawler
```bash
node scripts/crawl-enhanced.js
```

## What it does

1. **Fetches Faculty List**: Scrapes the main faculty page at https://sls.westlake.edu.cn/Our_Faculty
2. **Downloads Photos**: Saves faculty photos to `public/images/faculty/`
3. **Extracts Details**: Gets research areas and publications from individual faculty pages
4. **Generates Data**: Creates `src/data/faculty.json` for the tournament app

## Data Structure

Each faculty member includes:
- `id`: Unique identifier
- `name`: Full name with title
- `title`: Academic position
- `department`: School/Department
- `photo`: Path to photo image
- `researchAreas`: Array of research interests
- `publications`: Array of key publications
- `email`: Contact email

## Fallback Behavior

If the website is inaccessible, the crawler will generate realistic demo data based on known Westlake faculty members.

## Current Dataset

The app currently includes 12 faculty members across:
- School of Life Sciences (5 members)
- School of Engineering (4 members)
- School of Science (3 members)

## Customization

To adapt the crawler for other universities:
1. Update the URLs in `crawl-enhanced.js`
2. Modify the CSS selectors for the target website structure
3. Adjust the data extraction logic as needed