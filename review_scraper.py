#!/usr/bin/env python3
"""
SaaS Product Review Scraper
Scrapes reviews from G2 and Capterra for a given company within a date range.
"""

import argparse
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import time
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


class ReviewScraper(ABC):
    """Abstract base class for review scrapers"""
    
    def __init__(self, company_name: str, start_date: datetime, end_date: datetime):
        self.company_name = company_name
        self.start_date = start_date
        self.end_date = end_date
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Selenium WebDriver with Chrome"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
        except Exception as e:
            print(f"Warning: Could not setup Selenium driver: {str(e)}")
            print("Falling back to requests/BeautifulSoup...")
            self.driver = None
    
    def __del__(self):
        """Cleanup WebDriver on object destruction"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
    
    @abstractmethod
    def get_company_url(self) -> str:
        """Generate the URL for the company's review page"""
        pass
    
    @abstractmethod
    def scrape_reviews(self) -> List[Dict]:
        """Scrape all reviews within the date range"""
        pass
    
    @abstractmethod
    def parse_review(self, review_element) -> Optional[Dict]:
        """Parse a single review element"""
        pass
    
    def is_within_date_range(self, review_date: datetime) -> bool:
        """Check if a review date falls within the specified range"""
        return self.start_date <= review_date <= self.end_date
    
    def get_page_source(self, url: str) -> str:
        """Get page source using Selenium or requests as fallback"""
        if self.driver:
            try:
                self.driver.get(url)
                time.sleep(2)  # Wait for dynamic content
                return self.driver.page_source
            except Exception as e:
                print(f"  Selenium error: {str(e)}, falling back to requests...")
        
        # Fallback to requests
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            raise Exception(f"Failed to fetch page: {str(e)}")
    
    def save_to_json(self, reviews: List[Dict], filename: str):
        """Save reviews to a JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(reviews, f, indent=2, ensure_ascii=False)
            print(f"✓ Successfully saved {len(reviews)} reviews to {filename}")
        except Exception as e:
            raise Exception(f"Error saving to JSON file: {str(e)}")


class G2Scraper(ReviewScraper):
    """Scraper for G2 reviews"""
    
    def get_company_url(self) -> str:
        """Generate G2 URL for the company"""
        # G2 URLs typically follow pattern: https://www.g2.com/products/{company-name}/reviews
        company_slug = self.company_name.lower().replace(' ', '-')
        return f"https://www.g2.com/products/{company_slug}/reviews"
    
    def scrape_reviews(self) -> List[Dict]:
        """Scrape reviews from G2"""
        reviews = []
        page = 1
        
        print(f"Scraping G2 reviews for {self.company_name}...")
        
        while True:
            try:
                # G2 pagination typically uses ?page=N
                url = f"{self.get_company_url()}?page={page}"
                print(f"  Fetching page {page}...")
                
                page_source = self.get_page_source(url)
                soup = BeautifulSoup(page_source, 'html.parser')
                
                # Find review containers (G2 structure)
                # Note: Actual selectors may vary based on G2's current HTML structure
                review_elements = soup.find_all('div', class_=['paper paper--white paper--box', 'review'])
                
                if not review_elements:
                    # Try alternative selector
                    review_elements = soup.select('[itemprop="review"]')
                
                if not review_elements:
                    print(f"  No more reviews found on page {page}")
                    break
                
                page_reviews_count = 0
                stop_pagination = False
                
                for review_elem in review_elements:
                    review = self.parse_review(review_elem)
                    if review:
                        # Check if review is within date range
                        try:
                            review_date = datetime.strptime(review['date'], '%Y-%m-%d')
                            if self.is_within_date_range(review_date):
                                reviews.append(review)
                                page_reviews_count += 1
                            elif review_date < self.start_date:
                                # Reviews are typically in descending date order
                                stop_pagination = True
                                break
                        except ValueError:
                            # If date parsing fails, include the review
                            reviews.append(review)
                            page_reviews_count += 1
                
                print(f"  Found {page_reviews_count} reviews in date range on page {page}")
                
                if stop_pagination or page_reviews_count == 0:
                    break
                
                page += 1
                time.sleep(1)  # Be respectful to the server
                
                # Safety limit
                if page > 100:
                    print("  Reached maximum page limit (100)")
                    break
                    
            except requests.exceptions.RequestException as e:
                raise Exception(f"Network error while scraping G2: {str(e)}")
            except Exception as e:
                raise Exception(f"Error scraping G2 page {page}: {str(e)}")
        
        return reviews
    
    def parse_review(self, review_element) -> Optional[Dict]:
        """Parse a single G2 review"""
        try:
            review_data = {
                'title': '',
                'review_text': '',
                'date': '',
                'reviewer_name': '',
                'rating': None,
                'source': 'g2'
            }
            
            # Extract title
            title_elem = review_element.find('h3') or review_element.find('div', class_='review-title')
            if title_elem:
                review_data['title'] = title_elem.get_text(strip=True)
            
            # Extract review text
            text_elem = review_element.find('div', itemprop='reviewBody') or \
                       review_element.find('div', class_='review-text') or \
                       review_element.find('p', class_='review-text')
            if text_elem:
                review_data['review_text'] = text_elem.get_text(strip=True)
            
            # Extract date
            date_elem = review_element.find('time') or \
                       review_element.find('div', class_='review-date')
            if date_elem:
                date_str = date_elem.get('datetime') or date_elem.get_text(strip=True)
                review_data['date'] = self.parse_date(date_str)
            
            # Extract reviewer name
            name_elem = review_element.find('span', itemprop='author') or \
                       review_element.find('div', class_='reviewer-name')
            if name_elem:
                review_data['reviewer_name'] = name_elem.get_text(strip=True)
            
            # Extract rating
            rating_elem = review_element.find('div', class_='stars') or \
                         review_element.find('span', itemprop='ratingValue')
            if rating_elem:
                rating_text = rating_elem.get('aria-label') or rating_elem.get_text(strip=True)
                review_data['rating'] = self.extract_rating(rating_text)
            
            # Only return if we have at least title or review text
            if review_data['title'] or review_data['review_text']:
                return review_data
            
            return None
            
        except Exception as e:
            print(f"  Warning: Error parsing review: {str(e)}")
            return None
    
    def parse_date(self, date_str: str) -> str:
        """Parse various date formats to YYYY-MM-DD"""
        date_str = date_str.strip()
        
        # Common date formats
        formats = [
            '%Y-%m-%d',
            '%B %d, %Y',  # January 15, 2024
            '%b %d, %Y',  # Jan 15, 2024
            '%m/%d/%Y',   # 01/15/2024
            '%d/%m/%Y',   # 15/01/2024
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        return date_str  # Return as-is if parsing fails
    
    def extract_rating(self, rating_text: str) -> Optional[float]:
        """Extract numeric rating from text"""
        import re
        match = re.search(r'(\d+(?:\.\d+)?)', rating_text)
        if match:
            return float(match.group(1))
        return None


class CapterraScraper(ReviewScraper):
    """Scraper for Capterra reviews"""
    
    def get_company_url(self) -> str:
        """Generate Capterra URL for the company"""
        # Capterra URLs typically follow pattern: https://www.capterra.com/p/{id}/{company-name}/
        # For simplicity, we'll use search and then navigate to reviews
        company_slug = self.company_name.lower().replace(' ', '-')
        return f"https://www.capterra.com/p/{company_slug}/"
    
    def scrape_reviews(self) -> List[Dict]:
        """Scrape reviews from Capterra"""
        reviews = []
        page = 1
        
        print(f"Scraping Capterra reviews for {self.company_name}...")
        
        while True:
            try:
                # Capterra review pagination
                if page == 1:
                    url = self.get_company_url()
                else:
                    url = f"{self.get_company_url()}reviews/?page={page}"
                
                print(f"  Fetching page {page}...")
                
                page_source = self.get_page_source(url)
                soup = BeautifulSoup(page_source, 'html.parser')
                
                # Find review containers (Capterra structure)
                review_elements = soup.find_all('div', class_=['review', 'review-card']) or \
                                 soup.select('[data-test="review"]')
                
                if not review_elements:
                    print(f"  No more reviews found on page {page}")
                    break
                
                page_reviews_count = 0
                stop_pagination = False
                
                for review_elem in review_elements:
                    review = self.parse_review(review_elem)
                    if review:
                        # Check if review is within date range
                        try:
                            review_date = datetime.strptime(review['date'], '%Y-%m-%d')
                            if self.is_within_date_range(review_date):
                                reviews.append(review)
                                page_reviews_count += 1
                            elif review_date < self.start_date:
                                stop_pagination = True
                                break
                        except ValueError:
                            reviews.append(review)
                            page_reviews_count += 1
                
                print(f"  Found {page_reviews_count} reviews in date range on page {page}")
                
                if stop_pagination or page_reviews_count == 0:
                    break
                
                page += 1
                time.sleep(1)  # Be respectful to the server
                
                # Safety limit
                if page > 100:
                    print("  Reached maximum page limit (100)")
                    break
                    
            except requests.exceptions.RequestException as e:
                raise Exception(f"Network error while scraping Capterra: {str(e)}")
            except Exception as e:
                raise Exception(f"Error scraping Capterra page {page}: {str(e)}")
        
        return reviews
    
    def parse_review(self, review_element) -> Optional[Dict]:
        """Parse a single Capterra review"""
        try:
            review_data = {
                'title': '',
                'review_text': '',
                'date': '',
                'reviewer_name': '',
                'rating': None,
                'source': 'capterra'
            }
            
            # Extract title
            title_elem = review_element.find('h3') or \
                        review_element.find('div', class_='review-title') or \
                        review_element.select_one('[data-test="review-title"]')
            if title_elem:
                review_data['title'] = title_elem.get_text(strip=True)
            
            # Extract review text (Capterra often has pros/cons)
            text_elems = review_element.find_all('p', class_='review-text') or \
                        review_element.select('[data-test="review-text"]')
            if text_elems:
                review_texts = [elem.get_text(strip=True) for elem in text_elems]
                review_data['review_text'] = ' | '.join(review_texts)
            
            # Extract date
            date_elem = review_element.find('time') or \
                       review_element.find('span', class_='review-date') or \
                       review_element.select_one('[data-test="review-date"]')
            if date_elem:
                date_str = date_elem.get('datetime') or date_elem.get_text(strip=True)
                review_data['date'] = self.parse_date(date_str)
            
            # Extract reviewer name
            name_elem = review_element.find('span', class_='reviewer-name') or \
                       review_element.select_one('[data-test="reviewer-name"]')
            if name_elem:
                review_data['reviewer_name'] = name_elem.get_text(strip=True)
            
            # Extract rating
            rating_elem = review_element.find('div', class_='rating') or \
                         review_element.select_one('[data-test="rating"]')
            if rating_elem:
                rating_text = rating_elem.get('aria-label') or rating_elem.get_text(strip=True)
                review_data['rating'] = self.extract_rating(rating_text)
            
            # Only return if we have at least title or review text
            if review_data['title'] or review_data['review_text']:
                return review_data
            
            return None
            
        except Exception as e:
            print(f"  Warning: Error parsing review: {str(e)}")
            return None
    
    def parse_date(self, date_str: str) -> str:
        """Parse various date formats to YYYY-MM-DD"""
        date_str = date_str.strip()
        
        # Common date formats
        formats = [
            '%Y-%m-%d',
            '%B %d, %Y',  # January 15, 2024
            '%b %d, %Y',  # Jan 15, 2024
            '%m/%d/%Y',   # 01/15/2024
            '%d/%m/%Y',   # 15/01/2024
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        return date_str  # Return as-is if parsing fails
    
    def extract_rating(self, rating_text: str) -> Optional[float]:
        """Extract numeric rating from text"""
        import re
        match = re.search(r'(\d+(?:\.\d+)?)', rating_text)
        if match:
            return float(match.group(1))
        return None


class ScraperFactory:
    """Factory class to create appropriate scraper based on source"""
    
    @staticmethod
    def create_scraper(source: str, company_name: str, 
                      start_date: datetime, end_date: datetime) -> ReviewScraper:
        """Create and return appropriate scraper instance"""
        scrapers = {
            'g2': G2Scraper,
            'capterra': CapterraScraper
        }
        
        source_lower = source.lower()
        if source_lower not in scrapers:
            raise ValueError(f"Unsupported source: {source}. Supported sources: {', '.join(scrapers.keys())}")
        
        return scrapers[source_lower](company_name, start_date, end_date)


def validate_date(date_string: str) -> datetime:
    """Validate and parse date string"""
    try:
        return datetime.strptime(date_string, '%Y-%m-%d')
    except ValueError:
        raise ValueError(f"Invalid date format: {date_string}. Expected format: YYYY-MM-DD")


def validate_inputs(company_name: str, start_date: datetime, end_date: datetime, source: str):
    """Validate all input parameters"""
    if not company_name or not company_name.strip():
        raise ValueError("Company name cannot be empty")
    
    if start_date > end_date:
        raise ValueError(f"Start date ({start_date.date()}) cannot be after end date ({end_date.date()})")
    
    if end_date > datetime.now():
        raise ValueError("End date cannot be in the future")
    
    valid_sources = ['g2', 'capterra']
    if source.lower() not in valid_sources:
        raise ValueError(f"Invalid source: {source}. Must be one of: {', '.join(valid_sources)}")


def main():
    """Main function to run the scraper"""
    parser = argparse.ArgumentParser(
        description='Scrape SaaS product reviews from G2 and Capterra',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python review_scraper.py --company "Slack" --start 2024-01-01 --end 2024-12-31 --source g2
  python review_scraper.py --company "Zoom" --start 2024-06-01 --end 2024-12-31 --source capterra
        """
    )
    
    parser.add_argument(
        '--company',
        type=str,
        required=True,
        help='Company name (e.g., "Slack", "Zoom")'
    )
    
    parser.add_argument(
        '--start',
        type=str,
        required=True,
        help='Start date in YYYY-MM-DD format'
    )
    
    parser.add_argument(
        '--end',
        type=str,
        required=True,
        help='End date in YYYY-MM-DD format'
    )
    
    parser.add_argument(
        '--source',
        type=str,
        required=True,
        choices=['g2', 'capterra', 'G2', 'Capterra'],
        help='Review source (g2 or capterra)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Custom output filename (optional)'
    )
    
    args = parser.parse_args()
    
    try:
        # Parse and validate dates
        start_date = validate_date(args.start)
        end_date = validate_date(args.end)
        
        # Validate inputs
        validate_inputs(args.company, start_date, end_date, args.source)
        
        print("=" * 60)
        print(f"Review Scraper")
        print("=" * 60)
        print(f"Company: {args.company}")
        print(f"Date Range: {start_date.date()} to {end_date.date()}")
        print(f"Source: {args.source.upper()}")
        print("=" * 60)
        print()
        
        # Create scraper using factory pattern
        scraper = ScraperFactory.create_scraper(
            args.source,
            args.company,
            start_date,
            end_date
        )
        
        # Scrape reviews
        reviews = scraper.scrape_reviews()
        
        if not reviews:
            print("\n⚠ No reviews found for the specified criteria")
            print("  This could be due to:")
            print("  - No reviews exist in the date range")
            print("  - Invalid company name")
            print("  - Website structure has changed")
            print("  - Anti-scraping measures are in place")
            return 1
        
        # Generate output filename
        if args.output:
            output_filename = args.output
        else:
            company_slug = args.company.lower().replace(' ', '_')
            output_filename = f"reviews_{company_slug}_{args.source.lower()}.json"
        
        # Save to JSON
        scraper.save_to_json(reviews, output_filename)
        
        print(f"\n{'=' * 60}")
        print(f"Summary:")
        print(f"  Total reviews scraped: {len(reviews)}")
        print(f"  Output file: {output_filename}")
        print(f"{'=' * 60}")
        
        return 0
        
    except ValueError as e:
        print(f"\n✗ Validation Error: {str(e)}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n✗ Error: {str(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
