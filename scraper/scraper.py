from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import json

BASE_URL = "https://www.irishjobs.ie"


def get_job_listings(page, search_url):
    """
    Uses an already-open Playwright page to visit a search results URL
    and extract basic info for each job card.
    """
    page.goto(search_url, timeout=30000)
    page.wait_for_selector('article[data-testid="job-item"]', timeout=10000)

    html = page.content()
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.find_all("article", attrs={"data-testid": "job-item"})

    jobs = []
    for card in job_cards:
        title_tag = card.find("a", attrs={"data-testid": "job-item-title"})
        company_tag = card.find("span", attrs={"data-at": "job-item-company-name"})
        location_tag = card.find("span", attrs={"data-at": "job-item-location"})
        salary_tag = card.find("span", attrs={"data-at": "job-item-salary-info"})

        title = title_tag.get_text(strip=True) if title_tag else None
        job_url = BASE_URL + title_tag["href"] if title_tag else None
        company = company_tag.get_text(strip=True) if company_tag else None
        location = location_tag.get_text(strip=True) if location_tag else None
        salary = salary_tag.get_text(strip=True) if salary_tag else None

        jobs.append({
            "title": title,
            "company": company,
            "location": location,
            "salary": salary,
            "url": job_url
        })

    return jobs


def get_job_details(page, job_url):
    """
    Visits an individual job page and extracts the full description and skills list.
    """
    try:
        page.goto(job_url, timeout=30000, wait_until="domcontentloaded")
    except Exception as e:
        print(f"  Navigation warning (continuing anyway): {e}")

    page.wait_for_selector('div[data-at="section-text-jobDescription-content"]', timeout=10000)

    try:
        close_button = page.query_selector('button[aria-label="Close"]')
        if close_button:
            close_button.click()
    except Exception:
        pass

    html = page.content()
    soup = BeautifulSoup(html, "html.parser")

    desc_container = soup.find("div", attrs={"data-at": "section-text-jobDescription-content"})

    description = desc_container.get_text(separator=" ", strip=True) if desc_container else None

    skills = []
    if desc_container:
        skills_label = desc_container.find("strong", string="Skills:")
        if skills_label:
            skills_paragraph = skills_label.find_parent("p")
            skill_tags = skills_paragraph.find_all("span", class_="job-skills-pills")
            skills = [tag.get_text(strip=True) for tag in skill_tags]

    return {
        "description": description,
        "skills": skills
    }


if __name__ == "__main__":
    search_urls = [
        "https://www.irishjobs.ie/jobs/data-analyst-dublin",
        "https://www.irishjobs.ie/jobs/data-scientist-dublin",
        "https://www.irishjobs.ie/jobs/data-engineer-dublin",
        "https://www.irishjobs.ie/jobs/business-analyst-dublin",
        "https://www.irishjobs.ie/jobs/data-analyst-cork",
        "https://www.irishjobs.ie/jobs/data-scientist-cork",
        "https://www.irishjobs.ie/jobs/data-analyst-galway",
        "https://www.irishjobs.ie/jobs/data-engineer-cork",
    ]

    all_jobs = []

    # Stage 1: collect job listings from search pages (headless, fast)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for url in search_urls:
            jobs = get_job_listings(page, url)
            all_jobs.extend(jobs)
            print(f"Collected {len(jobs)} jobs from {url}")
            time.sleep(3)

        browser.close()

    print(f"\nStage 1 complete. Total jobs collected: {len(all_jobs)}\n")

    # Stage 2: visit each job page to get description + skills (visible browser)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for i, job in enumerate(all_jobs):
            print(f"[{i+1}/{len(all_jobs)}] Fetching details: {job['title']} at {job['company']}")
            try:
                details = get_job_details(page, job["url"])
                job["description"] = details["description"]
                job["skills"] = details["skills"]
            except Exception as e:
                print(f"  Failed to get details: {e}")
                job["description"] = None
                job["skills"] = []

            time.sleep(2)

        browser.close()

    print(f"\nStage 2 complete.")

    with open("data/raw_jobs_full.json", "w", encoding="utf-8") as f:
        json.dump(all_jobs, f, indent=2, ensure_ascii=False)

    print("Saved to data/raw_jobs_full.json")