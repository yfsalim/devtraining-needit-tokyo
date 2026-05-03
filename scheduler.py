#!/usr/bin/env python3
"""
Scheduler for real estate alerts.
Runs the alert service at regular intervals.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from real_estate_alerts import RealEstateAlertService
import time
import signal
import sys
from datetime import datetime

class AlertScheduler:
    def __init__(self, check_interval_hours: int = 6):
        self.scheduler = BackgroundScheduler()
        self.check_interval = check_interval_hours
        self.service = RealEstateAlertService()

    def start(self):
        """Start the scheduler."""
        # Schedule the job
        self.scheduler.add_job(
            self.run_check,
            IntervalTrigger(hours=self.check_interval),
            id="real_estate_check",
            name="Real Estate Alert Check",
            replace_existing=True
        )

        self.scheduler.start()

        print(f"Real Estate Alert Scheduler started")
        print(f"Checking every {self.check_interval} hours")
        print(f"First check will run immediately, then every {self.check_interval} hours")
        print("Press Ctrl+C to stop\n")

        # Run first check immediately
        self.run_check()

        # Keep the scheduler running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        print("\nScheduler stopped")
        sys.exit(0)

    def run_check(self):
        """Run a single alert check."""
        try:
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running alert check...")
            self.service.run()
        except Exception as e:
            print(f"Error during check: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Real Estate Alert Scheduler")
    parser.add_argument(
        "--interval",
        type=int,
        default=6,
        help="Check interval in hours (default: 6)"
    )

    args = parser.parse_args()

    scheduler = AlertScheduler(check_interval_hours=args.interval)

    # Handle Ctrl+C gracefully
    signal.signal(signal.SIGINT, lambda sig, frame: scheduler.stop())

    scheduler.start()
