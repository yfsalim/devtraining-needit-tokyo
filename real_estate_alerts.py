#!/usr/bin/env python3
"""
Real Estate Alerts Service
Monitors Zillow and Redfin for matching properties and sends email alerts.
"""

import requests
import smtplib
import json
import re
import hashlib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional
from urllib.parse import urlencode
from bs4 import BeautifulSoup

# Configuration
LOCATIONS = ["Ashburn, VA", "Leesburg, VA", "Lansdowne, VA"]
CRITERIA = {
    "min_garage": 2,
    "stories": ["2 story", "2-story"],
    "features": ["foyer", "high ceiling family room"]
}

class RealEstateAlertService:
    def __init__(self, config_file: str = "config.json"):
        self.config = self._load_config(config_file)
        self.listings_seen = set()
        self._load_seen_listings()

    def _load_config(self, config_file: str) -> Dict:
        """Load email and API configuration."""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self._create_default_config(config_file)

    def _create_default_config(self, config_file: str) -> Dict:
        """Create default config file."""
        config = {
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "your-email@gmail.com",
                "sender_password": "your-app-password",
                "recipient_email": "your-email@gmail.com"
            },
            "locations": LOCATIONS,
            "criteria": CRITERIA
        }
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"Config file created: {config_file}")
        print("Please update it with your email credentials before running.")
        return config

    def _load_seen_listings(self):
        """Load previously seen listing IDs to avoid duplicates."""
        try:
            with open("seen_listings.json", 'r') as f:
                data = json.load(f)
                self.listings_seen = set(data.get("listings", []))
        except FileNotFoundError:
            self.listings_seen = set()

    def _save_seen_listings(self):
        """Save seen listing IDs to avoid future duplicates."""
        with open("seen_listings.json", 'w') as f:
            json.dump({"listings": list(self.listings_seen)}, f)

    def search_zillow(self, location: str) -> List[Dict]:
        """
        Search Zillow for properties.
        Note: Zillow blocks automated requests. This uses Zillow's search URL format.
        """
        try:
            # Format: /homes/for_sale/
            params = {
                "searchQueryState": json.dumps({
                    "pagination": {},
                    "usersSearchTerm": location,
                    "mapBounds": {},
                    "regionSelection": [{"regionId": self._get_region_id(location), "regionType": 6}],
                    "isMapVisible": False,
                    "filterState": {
                        "price": {"min": 0},
                        "beds": {},
                        "baths": {},
                        "sqft": {},
                        "lot": {},
                        "daysOn": {"value": 7},
                        "isNewConstruction": {"value": True},
                        "isLotLand": {"value": False},
                        "isManufactured": {"value": False}
                    },
                    "isListVisible": True
                })
            }

            url = "https://www.zillow.com/homes/for_sale/"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

            # This is a placeholder - actual Zillow scraping requires more sophisticated methods
            print(f"Zillow search for {location} - requires API key or RapidAPI subscription")
            return []

        except Exception as e:
            print(f"Error searching Zillow: {e}")
            return []

    def search_redfin(self, location: str) -> List[Dict]:
        """
        Search Redfin for properties using public search URLs.
        """
        try:
            # Redfin URL format for searches
            search_params = {
                "al": "1",  # Show all properties
                "sort": "recentlySold"
            }

            # Replace spaces with dashes for URL
            location_slug = location.replace(" ", "-").lower()
            url = f"https://www.redfin.com/search?{urlencode(search_params)}&location={location}"

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                # Parse HTML - would need BeautifulSoup for production
                print(f"Connected to Redfin for {location}")
                return self._parse_redfin_html(response.text, location)

            return []

        except Exception as e:
            print(f"Error searching Redfin: {e}")
            return []

    def _get_region_id(self, location: str) -> int:
        """Get Zillow region ID for a location."""
        region_map = {
            "Ashburn, VA": 28237,
            "Leesburg, VA": 28293,
            "Lansdowne, VA": 28221
        }
        return region_map.get(location, 0)

    def _parse_redfin_html(self, html: str, location: str) -> List[Dict]:
        """Parse Redfin HTML response for listings."""
        listings = []
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Find all property cards (Redfin uses data attributes)
            property_cards = soup.find_all('div', {'class': re.compile(r'.*PropertyCard.*')})

            for card in property_cards:
                try:
                    # Extract listing data
                    listing = {
                        "source": "redfin",
                        "location": location
                    }

                    # Get address
                    address_elem = card.find('span', {'class': re.compile(r'.*address.*')})
                    if address_elem:
                        listing["address"] = address_elem.text.strip()

                    # Get price
                    price_elem = card.find('span', {'class': re.compile(r'.*price.*')})
                    if price_elem:
                        listing["price"] = price_elem.text.strip()

                    # Get property details
                    details_elem = card.find('div', {'class': re.compile(r'.*details.*')})
                    if details_elem:
                        listing["description"] = details_elem.text.strip()

                    # Generate unique ID
                    if "address" in listing:
                        listing["id"] = hashlib.md5(
                            (listing["address"] + location).encode()
                        ).hexdigest()
                        listing["redfin_url"] = f"https://www.redfin.com/search?location={location.replace(' ', '%20')}"

                        listings.append(listing)

                except Exception as e:
                    continue

            print(f"Found {len(listings)} properties on Redfin for {location}")

        except Exception as e:
            print(f"Error parsing Redfin HTML: {e}")

        return listings

    def matches_criteria(self, listing: Dict) -> bool:
        """Check if listing matches search criteria."""
        if not listing:
            return False

        description = (listing.get("description", "") + listing.get("title", "")).lower()

        # Check garage requirement
        garage_match = re.search(r'(\d+)\s*(?:car\s*)?garage', description)
        if garage_match:
            garage_count = int(garage_match.group(1))
            if garage_count < self.config["criteria"]["min_garage"]:
                return False
        else:
            # If garage not mentioned, might not match
            return False

        # Check for story requirement
        has_story = any(story.lower() in description for story in self.config["criteria"]["stories"])
        has_ceiling = "high ceiling" in description or "cathedral ceiling" in description

        if not (has_story or has_ceiling):
            return False

        # Check for foyer
        has_foyer = "foyer" in description or "grand foyer" in description

        return has_foyer

    def send_email(self, listings: List[Dict]):
        """Send email alert with matching listings."""
        if not listings:
            return

        try:
            config = self.config["email"]

            # Create email
            msg = MIMEMultipart("html")
            msg["Subject"] = f"New Real Estate Alerts - {len(listings)} matching properties"
            msg["From"] = config["sender_email"]
            msg["To"] = config["recipient_email"]

            # Create HTML body
            html_body = self._create_email_body(listings)
            msg.attach(MIMEText(html_body, "html"))

            # Send email
            with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
                server.starttls()
                server.login(config["sender_email"], config["sender_password"])
                server.send_message(msg)

            print(f"Email sent with {len(listings)} listings")

        except Exception as e:
            print(f"Error sending email: {e}")

    def _create_email_body(self, listings: List[Dict]) -> str:
        """Create HTML email body with listing details."""
        html = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; }
                .listing {
                    border: 1px solid #ddd;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 5px;
                }
                .price { font-size: 24px; font-weight: bold; color: #27ae60; }
                .address { font-size: 18px; font-weight: bold; }
                .details { color: #555; margin: 10px 0; }
                a { color: #2980b9; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>New Real Estate Alerts</h1>
            <p>Found <strong>{}</strong> properties matching your criteria:</p>
        """.format(len(listings))

        for listing in listings:
            html += f"""
            <div class="listing">
                <div class="address">{listing.get('address', 'N/A')}</div>
                <div class="price">{listing.get('price', 'N/A')}</div>
                <div class="details">
                    <p>{listing.get('description', '')}</p>
                    <p>
                        <a href="{listing.get('zillow_url', '#')}">View on Zillow</a> |
                        <a href="{listing.get('redfin_url', '#')}">View on Redfin</a>
                    </p>
                </div>
            </div>
            """

        html += """
        </body>
        </html>
        """
        return html

    def run(self):
        """Run the alert service."""
        print(f"Running real estate alerts check at {datetime.now()}")

        all_listings = []

        # Search each location
        for location in self.config["locations"]:
            print(f"\nSearching {location}...")

            # Search Zillow
            zillow_results = self.search_zillow(location)
            all_listings.extend(zillow_results)

            # Search Redfin
            redfin_results = self.search_redfin(location)
            all_listings.extend(redfin_results)

        # Filter for matches
        matching = [l for l in all_listings if self.matches_criteria(l)]

        # Filter out previously seen
        new_listings = [l for l in matching if l.get("id") not in self.listings_seen]

        # Track seen listings
        for listing in new_listings:
            self.listings_seen.add(listing.get("id"))
        self._save_seen_listings()

        # Send email if matches found
        if new_listings:
            self.send_email(new_listings)
            print(f"Alert sent for {len(new_listings)} new listings")
        else:
            print("No new matching listings found")


if __name__ == "__main__":
    service = RealEstateAlertService()
    service.run()
