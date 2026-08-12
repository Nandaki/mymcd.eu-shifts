

# **Shift Extractor and Google Calendar Integration**

**Description:**
This program is designed to extract employee shifts from the calendar on the [MyMcDonald's Employee Portal](https://mymcd.eu) using Selenium. The extracted data is then formatted into a structured format which is subsequently added to Google Calendar through the Google API.

**Features:**
- **Web Scraping**: Utilizes Selenium to navigate and scrape the shifts from the MyMcDonald's employee web portal.
- **Data Structuring**: Processes and organizes the extracted shift data into a structured format suitable for further use.
- **Google Calendar Integration**: Uses the Google Calendar API to add the structured shift data into Google Calendar, allowing for easy access and management.

**Structure:**
```
main.py                     entry point: scrape + sync in one run
setup.py                    one-time install + config wizard
mymcd_shifts/
  paths.py                  where config.json/credentials.json/token.json/Exported_shifts live
  scraper.py                Selenium scraping (also runnable standalone)
  calendar_sync.py          Google Calendar sync (also runnable standalone)
```

**Usage**:
1. Clone the repository from [GitHub](https://github.com/Nandaki/mymcd.eu-shifts).
2. Put your Google OAuth `credentials.json` in the repo root.
3. Run `python setup.py` — installs dependencies and writes `config.json`.
4. Run `python main.py` to scrape shifts and sync them to Google Calendar.

Each part can also run on its own: `python -m mymcd_shifts.scraper` (scrape
only), `python -m mymcd_shifts.calendar_sync` (sync the latest already
exported file, no re-scrape).

