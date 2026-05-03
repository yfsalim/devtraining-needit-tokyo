# Real Estate Alerts Setup Guide

This service monitors Zillow and Redfin for single-family homes matching your criteria in Ashburn, Leesburg, and Lansdowne, VA. Alerts are sent via email.

## Requirements

- Python 3.8+
- A Gmail account (or other SMTP email provider)
- Internet connection

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Config File
```bash
python real_estate_alerts.py
```

This creates `config.json` with default settings.

### 3. Configure Email Alerts

Edit `config.json` with your email credentials:

```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipient_email": "your-email@gmail.com"
  },
  "locations": ["Ashburn, VA", "Leesburg, VA", "Lansdowne, VA"],
  "criteria": {
    "min_garage": 2,
    "stories": ["2 story", "2-story"],
    "features": ["foyer", "high ceiling family room"]
  }
}
```

#### For Gmail Users:

1. Enable 2-Factor Authentication in your Google Account
2. Generate an App Password:
   - Go to [Google Account Security](https://myaccount.google.com/security)
   - Find "App passwords" (near the bottom)
   - Select "Mail" and "Windows Computer" (or your device type)
   - Use the generated 16-character password in `sender_password`

#### For Other Email Providers:

Update `smtp_server` and `smtp_port` accordingly:
- **Outlook**: `smtp.office365.com`, port `587`
- **Yahoo**: `smtp.mail.yahoo.com`, port `587`
- **Custom**: Check your provider's SMTP settings

### 4. Run the Service

**One-time check:**
```bash
python real_estate_alerts.py
```

**Schedule for recurring checks (Linux/Mac):**

Add to your crontab to run every 6 hours:
```bash
crontab -e
```

Add this line:
```
0 */6 * * * cd /path/to/devtraining-needit-tokyo && python real_estate_alerts.py
```

**Schedule for recurring checks (Windows):**

Use Task Scheduler to run `python real_estate_alerts.py` every 6 hours.

## How It Works

1. Searches Zillow and Redfin for properties in your locations
2. Filters for:
   - 2+ car garage
   - 2-story homes or high ceiling family rooms
   - Large foyer
3. Avoids sending duplicate alerts (tracks seen listings in `seen_listings.json`)
4. Sends email with property links when matches are found

## Customization

Edit `config.json` to change:
- **Locations**: Add more Virginia cities
- **Min garage**: Change from 2 to another number
- **Criteria features**: Modify search keywords

## Troubleshooting

**"Email authentication failed"**
- Verify your credentials in `config.json`
- For Gmail, ensure you used an App Password (not your regular password)
- Check that 2FA is enabled

**"No listings found"**
- This is normal initially. The service searches for very specific property types.
- Check that your locations are spelled correctly

**"Permission denied" on Linux/Mac**
- Make the script executable: `chmod +x real_estate_alerts.py`

## Notes

- Zillow and Redfin don't provide public APIs, so this uses web scraping
- To enable robust Zillow searching, consider purchasing a RapidAPI key
- The service gracefully handles rate limiting and temporary access restrictions
