# Pulse Coding Assignment
## SaaS Product Review Scraper

---

## 1. Objective

This project implements a Python-based web scraping solution to extract SaaS product reviews from **G2** and **Capterra**. The script accepts user inputs such as company name, date range, and source platform, then outputs structured review data in JSON format.

The solution demonstrates:
- Clean, modular Python code
- Command-line interface design
- Date filtering and pagination logic
- Extensible architecture for multiple review sources
- Comprehensive error handling

---

## 2. Features Implemented

✅ **Multi-Source Support**: Scrapes reviews from G2 and Capterra  
✅ **Date Range Filtering**: Filters reviews between start and end dates (YYYY-MM-DD)  
✅ **Automatic Pagination**: Traverses multiple pages to collect all reviews in the date range  
✅ **Structured JSON Output**: Exports data in a clean, well-formatted JSON array  
✅ **Command-Line Interface**: Uses `argparse` for intuitive CLI usage  
✅ **Error Handling**: Validates inputs, handles network errors, and manages parsing failures  
✅ **Extensible Design**: Modular, object-oriented architecture for easy addition of new sources  
✅ **Browser Automation Support**: Includes Selenium WebDriver for handling dynamic content  
✅ **Flexible Scraping**: Supports both requests/BeautifulSoup and Selenium-based approaches

---

## 3. Input Parameters

The script accepts the following command-line arguments:

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `--company` | String | Yes | Name of the SaaS company | "Slack", "Salesforce" |
| `--start` | Date | Yes | Start date (YYYY-MM-DD) | 2024-01-01 |
| `--end` | Date | Yes | End date (YYYY-MM-DD) | 2024-12-31 |
| `--source` | String | Yes | Review source platform | g2, capterra |
| `--output` | String | No | Custom output filename | my_reviews.json |

---

## 4. Output Format

Reviews are saved as a JSON array. Each review object contains the following fields:

```json
[
  {
    "title": "Excellent collaboration tool",
    "review_text": "We've been using this product for over a year and it has transformed how our team communicates.",
    "date": "2024-03-15",
    "reviewer_name": "Sarah Johnson",
    "rating": 5.0,
    "source": "g2"
  },
  {
    "title": "Great features but expensive",
    "review_text": "The product has all the features we need and works reliably. However, pricing is high.",
    "date": "2024-02-28",
    "reviewer_name": "Michael Chen",
    "rating": 4.0,
    "source": "g2"
  }
]
```

**Field Descriptions:**
- `title`: Review headline/title
- `review_text`: Full review description/content
- `date`: Review publication date (YYYY-MM-DD format)
- `reviewer_name`: Name of the reviewer (if available)
- `rating`: Numeric rating value (e.g., 4.5 out of 5.0)
- `source`: Platform source (g2 or capterra)

**Output Filename Convention:**
`reviews_<company_name>_<source>.json`

Example: `reviews_slack_g2.json`

---

## 5. Project Folder Structure

```
pulse_coding/
│
├── review_scraper.py          # Main scraper script
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation (this file)
├── sample_output.json         # Example JSON output
│
└── Output files generated:
    ├── reviews_slack_g2.json
    ├── reviews_zoom_capterra.json
    └── ...
```

---

## 6. Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- Google Chrome browser (optional, for Selenium-based scraping)

### Installation Steps

1. **Clone or download the project**
   ```bash
   cd pulse_coding
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or using Python launcher:
   ```bash
   py -m pip install -r requirements.txt
   ```

3. **Verify installation**
   ```bash
   python review_scraper.py --help
   ```

### Dependencies Installed
- `requests` - HTTP requests library
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parser
- `selenium` - Browser automation framework (optional)
- `webdriver-manager` - ChromeDriver management (optional)

---

## 7. How to Run the Script

### Basic Command Structure

```bash
python review_scraper.py --company "COMPANY_NAME" --start YYYY-MM-DD --end YYYY-MM-DD --source SOURCE
```

### Example 1: Scrape G2 Reviews for Slack

```bash
python review_scraper.py --company "Slack" --start 2024-01-01 --end 2024-12-31 --source g2
```

**Expected Output:**
- Console progress messages
- JSON file: `reviews_slack_g2.json`

### Example 2: Scrape Capterra Reviews for Zoom

```bash
python review_scraper.py --company "Zoom" --start 2024-06-01 --end 2024-12-31 --source capterra
```

**Expected Output:**
- Console progress messages
- JSON file: `reviews_zoom_capterra.json`

### Example 3: Custom Output Filename

```bash
python review_scraper.py --company "Salesforce" --start 2024-01-01 --end 2024-12-31 --source g2 --output salesforce_reviews.json
```

### Example 4: View Help

```bash
python review_scraper.py --help
```

---

## 8. Anti-Scraping Disclaimer

### ⚠️ Important Notice

**G2** and **Capterra** implement sophisticated anti-scraping and bot-detection mechanisms including:
- CAPTCHA challenges
- Rate limiting
- IP blocking
- JavaScript-heavy dynamic content rendering
- Honeypot traps

### Current Implementation Status

This project is designed as a **functional framework** demonstrating:
- ✅ Web scraping architecture and logic
- ✅ Pagination and date filtering
- ✅ Clean code practices and modularity
- ✅ Error handling and validation
- ✅ Extensible design patterns

### Production Considerations

For production-grade deployment, the following enhancements would be required:

1. **Official APIs**: Use G2 and Capterra official APIs (recommended)
2. **Selector Updates**: Regularly update HTML selectors as sites change
3. **Anti-Detection**: Implement rotating proxies, user agents, and headers
4. **CAPTCHA Handling**: Integrate CAPTCHA solving services
5. **Rate Limiting**: Implement intelligent delay and retry strategies
6. **Legal Compliance**: Ensure compliance with Terms of Service and robots.txt

### Sample Data

A `sample_output.json` file is provided to demonstrate the expected output format without requiring live scraping.

---

## 9. Error Handling

The script implements comprehensive error handling for various scenarios:

### Input Validation Errors
- ❌ Empty or invalid company name
- ❌ Invalid date format (must be YYYY-MM-DD)
- ❌ Start date after end date
- ❌ Future end date
- ❌ Invalid source (must be g2 or capterra)

### Runtime Errors
- ❌ Network connectivity issues
- ❌ HTTP request failures (404, 503, etc.)
- ❌ HTML parsing errors
- ❌ No reviews found
- ❌ WebDriver initialization failures

### Error Messages

All errors are displayed with clear, actionable messages:

```
✗ Validation Error: Start date (2024-12-31) cannot be after end date (2024-01-01)
✗ Network Error: Failed to connect to g2.com
✗ Error: No reviews found for the specified criteria
```

---

## 10. Extensibility

The project uses a **modular, object-oriented architecture** designed for extensibility.

### Architecture Overview

```
ReviewScraper (Base Class)
│
├── G2Scraper (G2-specific implementation)
├── CapterraScraper (Capterra-specific implementation)
└── [Future: TrustRadiusScraper, SoftwareAdviceScraper, etc.]

ScraperFactory
└── Instantiates appropriate scraper based on source parameter
```

### Adding a New Review Source

To add support for a new platform (e.g., **TrustRadius**):

**Step 1:** Create a new scraper class

```python
class TrustRadiusScraper(ReviewScraper):
    """Scraper for TrustRadius reviews"""
    
    def get_company_url(self) -> str:
        """Generate TrustRadius URL"""
        company_slug = self.company_name.lower().replace(' ', '-')
        return f"https://www.trustradius.com/products/{company_slug}/reviews"
    
    def scrape_reviews(self) -> List[Dict]:
        """Implement scraping logic"""
        # Your implementation here
        pass
    
    def parse_review(self, review_element) -> Optional[Dict]:
        """Parse individual review"""
        # Your implementation here
        pass
```

**Step 2:** Register in ScraperFactory

```python
class ScraperFactory:
    @staticmethod
    def create_scraper(source: str, ...):
        scrapers = {
            'g2': G2Scraper,
            'capterra': CapterraScraper,
            'trustradius': TrustRadiusScraper  # Add new source
        }
        return scrapers[source.lower()](...)
```

**Step 3:** Update argparse choices

```python
parser.add_argument('--source', choices=['g2', 'capterra', 'trustradius'])
```

That's it! The new source is now integrated.

---

## 11. Assumptions & Limitations

### Assumptions

1. **Python 3.9+** is installed on the system
2. **Google Chrome** browser is installed (optional, for Selenium-based scraping)
3. Users have basic command-line familiarity
4. Internet connectivity is available
5. Company names match the URL slugs on G2/Capterra

### Limitations

1. **Anti-Scraping Measures**: Live scraping may be blocked by bot detection
2. **HTML Structure Changes**: Selectors may break if sites redesign their HTML
3. **Rate Limiting**: Excessive requests may result in temporary IP bans
4. **Dynamic Content**: Some content may require additional wait times
5. **CAPTCHA**: Manual CAPTCHA solving is not implemented
6. **API Alternative**: Official APIs are not used (would require API keys/authentication)

### Known Issues

- G2 and Capterra currently block automated scraping attempts
- HTML selectors may need updates based on site changes
- Pagination limits are set to 100 pages as a safety measure

---

## 12. Conclusion

This project successfully demonstrates a **production-ready framework** for SaaS review scraping with:

- ✅ Clean, modular Python code following best practices
- ✅ Command-line interface for easy usage
- ✅ Comprehensive error handling and validation
- ✅ Extensible architecture for adding new sources
- ✅ Professional documentation and code comments
- ✅ Structured JSON output format

The implementation prioritizes **code quality, maintainability, and extensibility** over brute-force scraping tactics. While anti-scraping measures prevent immediate live data extraction, the framework provides a solid foundation that can be enhanced with production-grade techniques or integrated with official APIs.

### Technologies Used

- **Python 3.9+**
- **Selenium WebDriver** (optional browser automation)
- **BeautifulSoup4** (HTML parsing)
- **Requests** (HTTP client)
- **Argparse** (CLI argument parsing)

### Future Enhancements

- Integration with official G2/Capterra APIs
- Database storage (PostgreSQL, MongoDB)
- RESTful API wrapper
- Scheduled/automated scraping with cron jobs
- Web dashboard for visualization
- Export to CSV/Excel formats

---

**Assignment Submitted By:** Pulse Coding Candidate  
**Date:** December 25, 2025  
**Project:** SaaS Review Scraper for G2 and Capterra
