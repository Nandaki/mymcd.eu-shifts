import subprocess
import getpass

# Function to install dependencies
print("Installing dependencies...")
def install_dependencies():
    try:
        subprocess.check_call(["pip", "install", "selenium", "beautifulsoup4", "webdriver_manager", "google-auth-oauthlib", "google-auth-httplib2", "google-api-python-client", "tzlocal", "pytz"])
    except subprocess.CalledProcessError as e:
        print(f"An error occurred while installing dependencies: {e}")
        exit(1)

# Install dependencies
install_dependencies()

# Now we can safely import the required libraries
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Function to download the ChromeDriver
def download_chromedriver():
    print("Downloading ChromeDriver...")
    driver_path = ChromeDriverManager().install()
    print(f"ChromeDriver downloaded to: {driver_path}")
    return driver_path

# Function to find the Chrome executable path
def find_chrome_path():
    options = Options()
    chrome_path = options.binary_location
    print(f"Chrome executable path: {chrome_path}")
    return chrome_path

import tzlocal
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from mymcd_shifts.paths import CREDENTIALS_PATH, TOKEN_PATH, save_config

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def choose_calendar():
    """Authenticate with Google and let the user pick (or create) a calendar."""
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json())

    service = build('calendar', 'v3', credentials=creds)

    # Fetch the list of calendars
    calendar_list = service.calendarList().list().execute().get('items', [])
    print("Fetching all calendars:")
    for i, calendar in enumerate(calendar_list):
        print(f"{i + 1}. {calendar['summary']}")

    print("0. Create a new calendar")
    choice = input("Enter the number of the calendar you want to use: ").strip()

    while not choice.isdigit() or int(choice) < 0 or int(choice) > len(calendar_list):
        choice = input("Invalid choice. Please enter a valid number: ").strip()

    if choice == '0':
        new_calendar_name = input("Enter the name of the new calendar: ")
        local_timezone = tzlocal.get_localzone()
        new_calendar = {
            'summary': new_calendar_name,
            'timeZone': local_timezone.key  # Use 'key' instead of 'zone'
        }
        created_calendar = service.calendars().insert(body=new_calendar).execute()
        print(f"Created calendar: {created_calendar['id']}")
        return created_calendar
    else:
        chosen_calendar = calendar_list[int(choice) - 1]
        print(f"You have chosen: {chosen_calendar['summary']}")
        return chosen_calendar

if __name__ == '__main__':
    shift_page_url = input("Please enter the URL of the shift page: ").strip()
    while not shift_page_url:
        shift_page_url = input("The shift page URL cannot be blank. Please enter the URL of the shift page: ").strip()

    username = input("Please enter your username: ").strip()
    while not username:
        username = input("The username cannot be blank. Please enter your username: ").strip()

    password = getpass.getpass("Please enter your password: ").strip()
    while not password:
        password = getpass.getpass("The password cannot be blank. Please enter your password: ").strip()

    if not CREDENTIALS_PATH.exists():
        print(f"Error: {CREDENTIALS_PATH} does not exist. Please create the file with your credentials.")
        exit(1)

    chosen_calendar = choose_calendar()

    # Download WebDriver and find Chrome path
    driver_path = download_chromedriver()
    chrome_path = find_chrome_path()

    config = {
        "shift_page_url": shift_page_url,
        "username": username,
        "password": password,
        "driver_path": driver_path,
        "chrome_path": chrome_path,
        "calendar_id": chosen_calendar['id']
    }
    save_config(config)

    print("Configuration saved.")
