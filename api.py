#!/usr/bin/env python3
"""
Simple command-line tool to check IP fraud score and return JSON
Usage: python check_ip.py <ip_address>
By: @username_uNique
"""

import sys
import json
import cloudscraper
from bs4 import BeautifulSoup
import time
import random

def get_ip_fraud_score(ip_address):
    """
    Check fraud score for an IP address on scamalytics.com using cloudscraper
    
    Args:
        ip_address (str): The IP address to check
        
    Returns:
        dict: Dictionary containing fraud score and detailed information
    """
    url = f"https://scamalytics.com/ip/{ip_address}"
    
    # Create cloudscraper session (automatically handles Cloudflare)
    scraper = cloudscraper.create_scraper(
        browser={
            'browser': 'chrome',
            'platform': 'windows',
            'mobile': False
        },
        delay=5
    )
    
    try:
        # Add a small random delay to appear more human-like
        time.sleep(random.uniform(0.5, 1.5))
        
        # Make the request - cloudscraper will handle Cloudflare automatically
        response = scraper.get(url, timeout=30)
        response.raise_for_status()
          # Parse the HTML response
        soup = BeautifulSoup(response.text, 'html.parser')
        
        result = {
            'success': True,
            'ip_address': ip_address,
            'fraud_score': None,
            'risk_level': None,
            'details': {}
        }
        
        # Save HTML for debugging
        #with open('debug_response.html', 'w', encoding='utf-8') as f:
        #    f.write(response.text)

        # Extract fraud score - try multiple methods
        score_div = soup.find('div', class_='score')
        
        # Try alternative score selectors
        if not score_div:
            score_div = soup.find('div', id='score')
        if not score_div:
            score_div = soup.find('span', class_='score')
        
        # Try finding score in common patterns
        if not score_div:
            # Look for patterns like "Score: 75" or just "75"
            for elem in soup.find_all(['div', 'span', 'p', 'h1', 'h2', 'h3']):
                text = elem.get_text(strip=True)
                # Check if it's just a number (fraud score)
                if text.isdigit() and len(text) <= 3 and int(text) <= 100:
                    # Make sure it's not inside a table or other context
                    parent_class = elem.get('class', [])
                    if 'score' in str(parent_class).lower() or elem.name in ['h1', 'h2']:
                        score_div = elem
                        break
        if score_div:
            score_text = score_div.get_text(strip=True)
            # Clean up the score text - remove "Fraud Score:" prefix if present
            score_text = score_text.replace('Fraud Score:', '').replace('Score:', '').strip()
            # Extract just the number
            import re
            score_match = re.search(r'\d+', score_text)
            if score_match:
                result['fraud_score'] = score_match.group()
            else:
                result['fraud_score'] = score_text
        # Extract risk level - search entire page text
        page_text = soup.get_text()
        risk_keywords = [
            'Very High Risk', 'Very High Fraud Risk',
            'High Risk', 'High Fraud Risk',
            'Moderate Risk', 'Medium Risk',
            'Low Risk', 'Low Fraud Risk',
            'Very Low Risk', 'Very Low Fraud Risk',
            'Minimal Risk'
        ]
        
        for keyword in risk_keywords:
            if keyword in page_text:
                result['risk_level'] = keyword
                break
        
        # Also try to find risk level in specific elements
        if not result['risk_level']:
            for elem in soup.find_all(['div', 'span', 'p', 'h1', 'h2', 'h3', 'h4', 'td']):
                text = elem.get_text(strip=True).lower()
                if 'very high' in text and 'risk' in text:
                    result['risk_level'] = 'Very High Risk'
                    break
                elif 'high' in text and 'risk' in text and 'very' not in text:
                    result['risk_level'] = 'High Risk'
                    break
                elif 'moderate' in text and 'risk' in text:
                    result['risk_level'] = 'Moderate Risk'
                    break
                elif 'medium' in text and 'risk' in text:
                    result['risk_level'] = 'Moderate Risk'
                    break
                elif 'low' in text and 'risk' in text and 'very' not in text:
                    result['risk_level'] = 'Low Risk'
                    break
                elif 'very low' in text and 'risk' in text:
                    result['risk_level'] = 'Very Low Risk'
                    break
          # Extract detailed information - try multiple table selectors
        info_table = soup.find('table', class_='table')
        if not info_table:
            info_table = soup.find('table')
        
        if info_table:
            rows = info_table.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 2:
                    key = cols[0].get_text(strip=True)
                    value = cols[1].get_text(strip=True)
                    if key and value:  # Only add non-empty values
                        result['details'][key] = value
        
        # Try alternative parsing - divs with row class
        if not result['details']:
            for div in soup.find_all('div', class_='row'):
                label = div.find('div', class_='col-sm-4')
                value_div = div.find('div', class_='col-sm-8')
                if label and value_div:
                    key = label.get_text(strip=True)
                    value = value_div.get_text(strip=True)
                    if key and value:
                        result['details'][key] = value
        
        # Try dl/dt/dd structures
        if not result['details']:
            for dl in soup.find_all('dl'):
                terms = dl.find_all('dt')
                descriptions = dl.find_all('dd')
                for term, desc in zip(terms, descriptions):
                    key = term.get_text(strip=True)
                    value = desc.get_text(strip=True)
                    if key and value:
                        result['details'][key] = value
          # Try finding specific common fields by label text
        if not result['details']:
            common_labels = ['Country', 'ISP', 'Usage Type', 'Organization', 'Connection Type', 
                           'Region', 'City', 'Latitude', 'Longitude', 'Proxy', 'VPN']
            for label_text in common_labels:
                # Find elements containing the label
                for elem in soup.find_all(string=lambda t: t and label_text in t):
                    parent = elem.parent
                    # Try to find the next sibling or nearby element with the value
                    if parent:
                        next_elem = parent.find_next_sibling()
                        if next_elem:
                            value = next_elem.get_text(strip=True)
                            if value and value != label_text:
                                result['details'][label_text] = value
        
        # Add debug info if nothing was found
        if not result['fraud_score'] and not result['details']:
            result['debug_info'] = 'No data extracted. Check debug_response.html'
        
        return result
        
    except cloudscraper.exceptions.CloudflareChallengeError as e:
        return {
            'success': False,
            'error': f'Cloudflare challenge failed: {str(e)}',
            'ip_address': ip_address
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'ip_address': ip_address
        }

def validate_ip(ip_address):
    """
    Validate IP address format
    
    Args:
        ip_address (str): The IP address to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not ip_address:
        return False
    
    parts = ip_address.split('.')
    if len(parts) != 4:
        return False
    
    try:
        for part in parts:
            num = int(part)
            if num < 0 or num > 255:
                return False
        return True
    except ValueError:
        return False

def main():
    """
    Main function to run the IP fraud score checker
    """
    # Check if IP address is provided
    if len(sys.argv) < 2:
        result = {
            'success': False,
            'error': 'Usage: python check_ip.py <ip_address>'
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)
    
    ip_address = sys.argv[1].strip()
    
    # Validate IP address
    if not validate_ip(ip_address):
        result = {
            'success': False,
            'error': 'Invalid IP address format',
            'ip_address': ip_address
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)
    
    # Get fraud score
    result = get_ip_fraud_score(ip_address)
    
    # Output JSON
    print(json.dumps(result, indent=2))
    
    # Exit with appropriate code
    sys.exit(0 if result.get('success') else 1)

if __name__ == "__main__":
    main()
