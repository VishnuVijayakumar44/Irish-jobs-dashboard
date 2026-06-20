import pandas as pd
import json
import re

with open("data/raw_jobs_full.json", "r", encoding="utf-8") as f:
    raw_data = json.load(f)

df = pd.DataFrame(raw_data)

print(f"Loaded {len(df)} jobs")
print(df.head())
print(df.dtypes)

before = len(df)
df = df.drop_duplicates(subset=["title", "company", "salary"], keep="first")
after = len(df)

print(f"\nRemoved {before - after} duplicate postings")
print(f"Remaining: {after} jobs")


def parse_salary(salary_text):
    """
    Extracts min and max salary as numbers from text like
    '€96,000 - €108,000 per annum'. Returns (None, None) if not parseable.
    """
    if not salary_text or "Not Disclosed" in salary_text:
        return None, None

    numbers = re.findall(r"[\d,]+", salary_text)
    numbers = [int(n.replace(",", "")) for n in numbers if n.replace(",", "").isdigit()]

    if len(numbers) == 2:
        return numbers[0], numbers[1]
    elif len(numbers) == 1:
        return numbers[0], numbers[0]
    else:
        return None, None


df[["salary_min", "salary_max"]] = df["salary"].apply(
    lambda x: pd.Series(parse_salary(x))
)

print(f"\nJobs with parsed salary: {df['salary_min'].notna().sum()} / {len(df)}")
print(df[["salary", "salary_min", "salary_max"]].head(10))

print("\nUnique locations:")
print(df["location"].value_counts())


def extract_county(location_text):
    """
    Extracts a standardized county name from messy location text.
    """
    if not location_text:
        return "Unknown"

    if "County" in location_text:
        county = location_text.split("County")[-1].strip()
        return county

    known_counties = {
        "Dublin": "Dublin", "Cork": "Cork", "Galway": "Galway",
        "Limerick": "Limerick", "Waterford": "Waterford", "Kerry": "Kerry",
        "Louth": "Louth", "Meath": "Meath", "Clare": "Clare",
        "Carlow": "Carlow", "Moneygall": "Offaly", "Blanchardstown": "Dublin"
    }

    for keyword, county in known_counties.items():
        if keyword in location_text:
            return county

    return location_text.split(",")[0].strip()


df["county"] = df["location"].apply(extract_county)

print("\nJobs by county:")
print(df["county"].value_counts())

skills_exploded = df.explode("skills")
skills_exploded = skills_exploded[skills_exploded["skills"].notna()]

skill_aliases = {
    "PowerBI": "Power BI",
    "Power Bi": "Power BI",
    "MS Excel": "Excel",
    "Microsoft Excel": "Excel",
    "MS Fabric": "Microsoft Fabric",
}

skills_exploded["skills"] = skills_exploded["skills"].replace(skill_aliases)

print("\nTop 15 skills mentioned:")
print(skills_exploded["skills"].value_counts().head(15))

noise_terms = {
    "Business Analyst", "Data Analyst", "Data Engineer", "Data Scientist",
    "Dublin", "Cork", "Galway", "Hybrid", "Remote", "Full Time", "Part Time",
    "Permanent", "Contract", "Data"
}

skills_exploded_clean = skills_exploded[~skills_exploded["skills"].isin(noise_terms)]

print("\nTop 15 skills (cleaned):")
print(skills_exploded_clean["skills"].value_counts().head(15))

df_export = df.drop(columns=["description"])
df_export.to_csv("data/clean_jobs.csv", index=False)
print(f"\nSaved {len(df_export)} jobs to data/clean_jobs.csv")

skills_exploded_clean.to_csv("data/clean_skills.csv", index=False)
print(f"Saved {len(skills_exploded_clean)} skill mentions to data/clean_skills.csv")