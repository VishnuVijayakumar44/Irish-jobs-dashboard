# Irish Data Jobs Market Dashboard

A web-scraped, interactive dashboard analyzing data-role job postings in Ireland, built end-to-end in Python, from scraping IrishJobs.ie through to a styled Plotly Dash dashboard.

![Dashboard preview](screenshots/dashboard-preview.png)

## What it does

This project scrapes live data-role job listings from IrishJobs.ie, cleans and structures the data, and visualizes it in an interactive dashboard showing:

- **Top skills in demand**: most frequently mentioned technical skills across postings
- **Job postings by county**: geographic distribution of data roles in Ireland
- **Average salary range by role category**: Data Analyst, Data Scientist, Data Engineer, and Business Analyst roles compared
- **Top hiring companies**: which employers and recruitment agencies are posting the most roles

## Tech stack

- **Playwright**: browser automation for scraping (handles IrishJobs.ie's bot detection)
- **BeautifulSoup**: HTML parsing
- **Pandas**: data cleaning, deduplication, and transformation
- **Plotly / Dash**: interactive dashboard and charts
- **Custom CSS**: dark-themed dashboard styling

## How it works

The project runs as a three-stage pipeline:

1. **`scraper/scraper.py`**: uses Playwright to search IrishJobs.ie across multiple role/location combinations, then visits each individual job listing to extract title, company, location, salary, full description, and tagged skills. Saves raw output to `data/raw_jobs_full.json`.

2. **`scraper/clean_data.py`**: loads the raw JSON, removes duplicate/reposted listings, parses salary text into numeric min/max values, standardizes locations into counties, and normalizes near-duplicate skill names (e.g. "PowerBI" becomes "Power BI"). Outputs `data/clean_jobs.csv` and `data/clean_skills.csv`.

3. **`dashboard/app.py`**: loads the cleaned CSVs and renders the interactive Dash dashboard.

## Methodology & limitations

This dashboard is a **snapshot**, not a complete or historical view of the Irish jobs market. Specifically:

- Data was collected from the **first page of results only** across 8 role/location search combinations (`data analyst`, `data scientist`, `data engineer`, `business analyst`, each searched against Dublin, Cork, and Galway), in line with IrishJobs.ie's `robots.txt` restrictions, which disallow scraping paginated (`?page=`) results.
- The snapshot reflects whatever listings were live on IrishJobs.ie at the time of scraping (20 June 2026), some recently posted, others older but not yet expired.
- Roughly **68% of listings** did not disclose a salary and are excluded from the salary chart.
- "Top hiring companies" includes recruitment agencies (e.g. Reperio Human Capital), who post on behalf of multiple end-client employers. This is not the same as direct in-house hiring volume.
- The scraper can be re-run at any time to capture a fresh snapshot. Running it repeatedly over time would allow for genuine trend analysis, which this single-run version does not provide.

## Project structure

```
irish-jobs-dashboard/
├── scraper/
│   ├── scraper.py          # Playwright scraper
│   └── clean_data.py       # Data cleaning pipeline
├── data/
│   ├── raw_jobs_full.json  # Raw scraped data
│   ├── clean_jobs.csv      # Cleaned job listings
│   └── clean_skills.csv    # Exploded, normalized skills data
├── dashboard/
│   ├── app.py               # Dash application
│   └── assets/
│       └── style.css        # Dashboard styling
├── screenshots/
│   └── dashboard-preview.png
├── requirements.txt
└── README.md
```

## Running it locally

1. Clone the repository:
```bash
   git clone https://github.com/VishnuVijayakumar44/irish-jobs-dashboard.git
   cd irish-jobs-dashboard
```

2. Create and activate a virtual environment:
```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
```

3. Install dependencies:
```bash
   pip install -r requirements.txt
   playwright install chromium
```

4. (Optional) Re-run the scraper to get fresh data:
```bash
   python scraper/scraper.py
   python scraper/clean_data.py
```

5. Launch the dashboard:
```bash
   python dashboard/app.py
```

6. Open `http://127.0.0.1:8050/` in your browser.

## Notes on scraping responsibly

This scraper respects IrishJobs.ie's `robots.txt` rules. It does not access disallowed paths (e.g. paginated search results), uses a real browser rather than spoofed headers, and includes pacing delays between requests. Data is collected for personal portfolio/educational analysis only.

## Author

Built by [Vishnu Vijayakumar](https://github.com/VishnuVijayakumar44) as a portfolio project.