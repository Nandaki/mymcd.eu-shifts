"""Scrape shifts from mymcd.eu and sync them to Google Calendar."""
import logging

from mymcd_shifts.scraper import scrape_shifts, save_shift_data
from mymcd_shifts.calendar_sync import sync_to_calendar


def main():
    shifts = scrape_shifts()
    save_shift_data(shifts)
    for shift in shifts:
        print(shift)

    sync_to_calendar(shifts)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.error(f"An error occurred: {e}")
