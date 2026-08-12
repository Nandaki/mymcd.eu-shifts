import datetime
import json
import logging
import os
import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from .paths import CREDENTIALS_PATH, EXPORT_DIR, TOKEN_PATH, load_config

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def authenticate_google_calendar():
    """Authenticate and return the Google Calendar service."""
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logging.info("Refreshing expired credentials.")
            creds.refresh(Request())
        else:
            logging.info("Initiating new authentication flow.")
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json())

    return build('calendar', 'v3', credentials=creds)


def get_latest_shift_data():
    """Retrieve the most recently exported shift data file, keeping only the last 4."""
    files = [os.path.join(EXPORT_DIR, f) for f in os.listdir(EXPORT_DIR)]
    if not files:
        raise FileNotFoundError("No shift data files found in the Exported_shifts directory.")

    latest_file = max(files, key=os.path.getctime)
    with open(latest_file, 'r') as f:
        shift_data = json.load(f)

    if len(files) > 8:
        files.sort(key=os.path.getctime)
        for file_path in files[:-4]:
            os.remove(file_path)
            logging.info(f"Deleted old shift file: {file_path}")

    return shift_data


def delete_events_in_current_month(service, calendar_id, timezone):
    """Delete all events in the current month."""
    now = datetime.datetime.now(timezone)
    time_min = timezone.localize(datetime.datetime(now.year, now.month, 1))
    if now.month == 12:
        next_month = datetime.datetime(now.year + 1, 1, 1)
    else:
        next_month = datetime.datetime(now.year, now.month + 1, 1)
    time_max = timezone.localize(next_month)

    events = service.events().list(
        calendarId=calendar_id,
        timeMin=time_min.isoformat(),
        timeMax=time_max.isoformat(),
        singleEvents=True,
        orderBy='startTime'
    ).execute().get('items', [])
    logging.info(f"Found {len(events)} events to delete.")

    for event in events:
        service.events().delete(calendarId=calendar_id, eventId=event['id']).execute()


def add_shifts_to_calendar(service, calendar_id, shift_data, timezone):
    """Add shifts to the Google Calendar."""
    now = datetime.datetime.now(timezone)

    for shift in shift_data:
        shift_date = shift.get('date')
        shift_time = shift.get('time')

        if '-' not in shift_time:
            logging.warning(f"Invalid time format for shift on {shift_date}: {shift_time}")
            continue

        try:
            start_time_str, end_time_str = [t.strip() for t in shift_time.split('-')]
            start_datetime = timezone.localize(datetime.datetime.strptime(
                f"{now.year}-{now.month:02d}-{shift_date} {start_time_str}", "%Y-%m-%d %H:%M"
            ))
            end_datetime = timezone.localize(datetime.datetime.strptime(
                f"{now.year}-{now.month:02d}-{shift_date} {end_time_str}", "%Y-%m-%d %H:%M"
            ))

            event_body = {
                'summary': 'Směna McDonalds',
                'location': 'McDonalds Globus Liberec, Sousedská 611',
                'colorId': '5',
                'start': {'dateTime': start_datetime.isoformat(), 'timeZone': 'Europe/Prague'},
                'end': {'dateTime': end_datetime.isoformat(), 'timeZone': 'Europe/Prague'},
            }
            event_result = service.events().insert(calendarId=calendar_id, body=event_body).execute()
            logging.info(f"Created event: {event_result['summary']} on {shift_date}")
        except Exception as e:
            logging.error(f"Error creating event for shift on {shift_date}: {e}")


def sync_to_calendar(shift_data):
    """Wipe the current month's shifts and re-add them from shift_data."""
    config = load_config()
    calendar_id = config.get('calendar_id')
    if not calendar_id:
        raise ValueError("Calendar ID is missing in config.json.")

    service = authenticate_google_calendar()
    timezone = pytz.timezone('Europe/Prague')

    delete_events_in_current_month(service, calendar_id, timezone)
    add_shifts_to_calendar(service, calendar_id, shift_data, timezone)


def main():
    logging.info("Shift synchronization script started.")
    try:
        sync_to_calendar(get_latest_shift_data())
        logging.info("Shift synchronization completed successfully.")
    except Exception:
        logging.exception("An unexpected error occurred.")


if __name__ == "__main__":
    main()
