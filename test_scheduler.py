"""
Simple test script to verify APScheduler is working correctly
This runs every minute instead of every hour for quick testing
"""

from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import signal
import sys

def test_job():
    """Test function that prints the current time"""
    print(f"\n{'='*50}")
    print(f"✓ Job executed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")

def signal_handler(signum, frame):
    """Handle graceful shutdown on Ctrl+C"""
    print("\n🛑 Stopping scheduler...")
    sys.exit(0)

def main():
    # Register signal handler
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("\n" + "="*50)
    print("⏰ SCHEDULER TEST - RUNS EVERY MINUTE")
    print("="*50)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Press Ctrl+C to stop")
    print("="*50 + "\n")
    
    # Create scheduler
    scheduler = BlockingScheduler()
    
    # Schedule job to run every minute at second 0
    scheduler.add_job(
        test_job,
        trigger=CronTrigger(second=0),  # Run every minute at second 0
        id='test_job',
        name='Test Job Every Minute'
    )
    
    print("⏰ Scheduler configured to run every minute")
    print("⏳ Waiting for next minute...\n")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\n✅ Scheduler stopped successfully\n")

if __name__ == "__main__":
    main()
