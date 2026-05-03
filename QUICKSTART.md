# Quick Start - Real Estate Alerts

Get alerts for single-family homes matching your criteria in 5 minutes.

## 1. Install
```bash
pip install -r requirements.txt
```

## 2. Configure
```bash
python real_estate_alerts.py
```

Edit the generated `config.json` with:
- Your email address
- Gmail App Password (or your email provider's SMTP credentials)

## 3. Test
```bash
python real_estate_alerts.py
```

You should get an email with any matching listings.

## 4. Schedule (Recurring Alerts)

Run checks automatically every 6 hours:

```bash
python scheduler.py
```

Or with custom interval:
```bash
python scheduler.py --interval 3
```

## What It Searches For

✅ **Locations**: Ashburn, Leesburg, Lansdowne, VA  
✅ **Property Type**: Single-family homes  
✅ **Garage**: 2+ car garage  
✅ **Structure**: 2-story or high ceiling family room  
✅ **Features**: Large foyer  

## How to Get Gmail App Password

1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable 2-Factor Authentication (if not already)
3. Search for "App passwords" in Security settings
4. Select Mail + Windows Computer (or your device)
5. Copy the 16-character password
6. Use in `config.json` as `sender_password`

## Check Results

- Emails arrive at your configured email address
- Click links to view on Zillow or Redfin
- Read on your iPhone in Mail app
- Service tracks seen listings to avoid duplicate alerts

## Stop Alerts

Press `Ctrl+C` to stop the scheduler, or comment out the cron job (Linux/Mac).
