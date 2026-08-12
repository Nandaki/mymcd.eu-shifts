import json
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

from .paths import EXPORT_DIR, load_config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def initialize_driver(chrome_path):
    """Initializes the Chrome WebDriver with the specified Chrome executable path."""
    options = Options()
    options.binary_location = chrome_path
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver


def login(driver, username, password):
    """Logs into the website using the provided credentials."""
    driver.get('https://mymcd.eu/login/')
    wait = WebDriverWait(driver, 10)

    username_input = wait.until(EC.presence_of_element_located((By.ID, 'username')))
    password_input = driver.find_element(By.ID, 'password')
    login_button = driver.find_element(By.CSS_SELECTOR, 'input[type="submit"]')

    username_input.send_keys(username)
    password_input.send_keys(password)
    login_button.click()


def navigate_to_shifts_page(driver, shift_page_url):
    """Navigates to the shifts page after logging in."""
    driver.get(shift_page_url)
    wait = WebDriverWait(driver, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'MuiGrid-item')))


def extract_shift_data(page_source):
    """Extracts shift data from the page source using BeautifulSoup."""
    shifts = []
    soup = BeautifulSoup(page_source, 'html.parser')
    shift_items = soup.find_all('div', class_='MuiGrid-item')

    for shift in shift_items:
        date_element = shift.find('h2')
        date = date_element.text.strip() if date_element else 'N/A'
        if not date.isdigit():
            date = 'N/A'

        time_element = shift.find('span', class_='MuiTypography-body2')
        time_text = time_element.text.strip() if time_element else 'N/A'
        if time_text and all(char.isdigit() or char in [':', ' ', '-'] for char in time_text):
            time_value = time_text
        else:
            time_value = 'N/A'

        if date != 'N/A' and time_value != 'N/A':
            shifts.append({'date': date, 'time': time_value})

    logging.info(f"Found {len(shifts)} shifts")
    return shifts


def save_shift_data(shifts):
    """Saves the extracted shift data to a timestamped JSON file in Exported_shifts/."""
    current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"exported_shifts_{current_time}.json"

    EXPORT_DIR.mkdir(exist_ok=True)
    file_path = EXPORT_DIR / filename
    with file_path.open('w') as file:
        json.dump(shifts, file)

    logging.info(f"Shift data saved to file: {file_path}")


def scrape_shifts():
    """Logs in, scrapes the shifts page and returns the shift list."""
    config = load_config()
    driver = initialize_driver(config['chrome_path'])
    try:
        login(driver, config['username'], config['password'])
        navigate_to_shifts_page(driver, config['shift_page_url'])
        page_source = driver.page_source
    finally:
        driver.quit()

    return extract_shift_data(page_source)


def main():
    try:
        shifts = scrape_shifts()
        save_shift_data(shifts)
        for shift in shifts:
            print(shift)
    except Exception as e:
        logging.error(f"An error occurred: {e}")


if __name__ == "__main__":
    main()
