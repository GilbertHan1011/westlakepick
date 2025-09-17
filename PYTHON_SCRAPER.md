# Python Faculty Data Scraper

A robust Python web scraper to fetch faculty information from the Westlake University website.

## Features

- **Multi-strategy scraping**: Tries multiple CSS selectors to find faculty data
- **Photo downloading**: Automatically downloads and saves faculty photos
- **Data extraction**: Extracts research areas and publications from individual faculty pages
- **Smart fallback**: Uses realistic demo data if website is inaccessible
- **JSON output**: Saves data in format compatible with the tournament app
- **Error handling**: Comprehensive logging and graceful error recovery

## Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Or install individual packages:**
```bash
pip install requests beautifulsoup4 lxml
```

## Usage

### Run the Python scraper:
```bash
# Using npm script
npm run crawl:python

# Or directly
python3 scripts/faculty_scraper.py
```

### What it does:

1. **Fetches faculty list** from https://sls.westlake.edu.cn/Our_Faculty
2. **Downloads photos** to `public/images/faculty/`
3. **Extracts details** from individual faculty pages
4. **Saves JSON data** to `src/data/faculty.json`

## Output Structure

The scraper creates:

### JSON Data (`src/data/faculty.json`)
```json
[
  {
    "id": 1,
    "name": "Dr. Xiaoliang Sunney Xie",
    "title": "Chair Professor",
    "department": "School of Life Sciences",
    "photo": "/images/faculty/xiaoliang-sunney-xie.jpg",
    "researchAreas": ["Single Molecule Biophysics", "Systems Biology"],
    "publications": ["Single-molecule enzymology", "CRISPR applications"],
    "email": "xiaoliangsunneyxie@westlake.edu.cn"
  }
]
```

### Directory Structure
```
public/images/faculty/
├── xiaoliang-sunney-xie.jpg
├── tian-xu.jpg
├── wenjie-bian.jpg
└── ...
```

## Features in Detail

### Smart Text Extraction
- Cleans and normalizes text content
- Removes extra whitespace and special characters
- Generates safe filenames from faculty names

### Photo Management
- Downloads images with proper extensions (.jpg, .png, .gif, .webp)
- Handles relative and absolute URLs
- Creates fallback placeholder for failed downloads
- Saves images with clean, safe filenames

### Research Area Detection
- Searches for keywords: "research", "interest", "area", "field", "focus"
- Extracts from structured lists and inline content
- Filters and validates extracted research areas
- Limits to 5 most relevant areas per faculty

### Publication Extraction
- Finds sections with keywords: "publication", "paper", "article", "journal"
- Extracts from lists and structured content
- Validates publication text length and content
- Limits to 5 key publications per faculty

### Error Handling
- Comprehensive logging at INFO, WARNING, and ERROR levels
- Graceful handling of network timeouts and HTTP errors
- Fallback data generation if scraping fails
- Detailed error reporting for debugging

## Customization

### For Other Universities
1. Update URLs:
```python
self.base_url = "https://your-university.edu"
self.faculty_url = f"{self.base_url}/faculty"
```

2. Modify CSS selectors:
```python
selectors = [
    '.faculty-card',    # Add your university's selectors
    '.professor-item',
    '.staff-member'
]
```

3. Adjust data extraction logic based on website structure

### Advanced Configuration
- Modify timeout values for slower connections
- Adjust rate limiting delays between requests
- Customize fallback data for your institution
- Update department classification logic

## Troubleshooting

### Common Issues

1. **Network timeouts**: Increase timeout values in the script
2. **Missing dependencies**: Run `pip install -r requirements.txt`
3. **Permission errors**: Ensure write access to `public/images/faculty/`
4. **Empty results**: Check if website structure has changed

### Debug Mode
Add verbose logging:
```python
logging.basicConfig(level=logging.DEBUG)
```

## Comparison with JavaScript Scraper

| Feature | Python Scraper | JavaScript Scraper |
|---------|---------------|-------------------|
| **Speed** | Fast | Moderate |
| **Dependencies** | requests, bs4 | axios, cheerio |
| **Error Handling** | Comprehensive | Basic |
| **Photo Download** | Built-in | Built-in |
| **Fallback Data** | Realistic | Demo data |
| **Logging** | Professional | Console |

## License

This scraper is part of the Westlake Faculty Tournament project and follows the same licensing terms.