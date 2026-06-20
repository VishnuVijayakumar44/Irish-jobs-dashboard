import os
import dash
from dash import dcc, html
import pandas as pd
import plotly.express as px
import plotly.io as pio

pio.templates.default = "plotly_dark"

CHART_COLORS = ["#E8A33D", "#5B7FDE", "#4A9D7F", "#D45D79"]

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "..", "data")

jobs_df = pd.read_csv(os.path.join(DATA_DIR, "clean_jobs.csv"))
skills_df = pd.read_csv(os.path.join(DATA_DIR, "clean_skills.csv"))

print(f"Loaded {len(jobs_df)} jobs and {len(skills_df)} skill mentions")

top_skills = skills_df["skills"].value_counts().head(10).reset_index()
top_skills.columns = ["skill", "count"]

fig_skills = px.bar(
    top_skills,
    x="count",
    y="skill",
    orientation="h",
    title="Top 10 Skills in Demand",
    labels={"count": "Number of Job Postings", "skill": "Skill"},
    color_discrete_sequence=CHART_COLORS
)
fig_skills.update_layout(yaxis={"categoryorder": "total ascending"})

county_counts = jobs_df["county"].value_counts().reset_index()
county_counts.columns = ["county", "count"]

fig_county = px.bar(
    county_counts,
    x="county",
    y="count",
    title="Job Postings by County",
    labels={"count": "Number of Job Postings", "county": "County"},
    color_discrete_sequence=CHART_COLORS
)


def categorize_role(title):
    title_lower = title.lower()
    if "scientist" in title_lower:
        return "Data Scientist"
    elif "engineer" in title_lower:
        return "Data Engineer"
    elif "business analyst" in title_lower:
        return "Business Analyst"
    elif "analyst" in title_lower:
        return "Data Analyst"
    else:
        return "Other"


salary_df = jobs_df.dropna(subset=["salary_min", "salary_max"]).copy()
salary_df["category"] = salary_df["title"].apply(categorize_role)

category_salary = salary_df.groupby("category")[["salary_min", "salary_max"]].mean().reset_index()
category_salary["salary_min"] = category_salary["salary_min"].round(0)
category_salary["salary_max"] = category_salary["salary_max"].round(0)

fig_salary = px.bar(
    category_salary.sort_values("salary_min"),
    x="category",
    y=["salary_min", "salary_max"],
    title="Average Salary Range by Role Category",
    labels={"value": "Salary (€)", "category": "Role Category", "variable": "Range"},
    barmode="group",
    color_discrete_sequence=CHART_COLORS
)

top_companies = jobs_df["company"].value_counts().head(10).reset_index()
top_companies.columns = ["company", "count"]

fig_companies = px.bar(
    top_companies,
    x="count",
    y="company",
    orientation="h",
    title="Top Hiring Companies",
    labels={"count": "Number of Job Postings", "company": "Company"},
    color_discrete_sequence=CHART_COLORS
)
fig_companies.update_layout(yaxis={"categoryorder": "total ascending"})

for fig in [fig_skills, fig_county, fig_salary, fig_companies]:
    fig.update_layout(
        plot_bgcolor="#1A1F2E",
        paper_bgcolor="#1A1F2E",
        font_color="#C9D1E0"
    )

app = dash.Dash(__name__)

total_jobs = len(jobs_df)
total_companies = jobs_df["company"].nunique()
total_skills = skills_df["skills"].nunique()

app.layout = html.Div([

    html.Div([
        html.H1("Irish Data Jobs Market Dashboard"),
        html.P("A snapshot of live data-role listings on IrishJobs.ie"),
        html.Div([
            html.Div([html.Span(str(total_jobs), className="stat-number"), html.Span(" jobs analyzed", className="stat-label")]),
            html.Div([html.Span(str(total_companies), className="stat-number"), html.Span(" companies", className="stat-label")]),
            html.Div([html.Span(str(total_skills), className="stat-number"), html.Span(" unique skills", className="stat-label")]),
        ], className="stats-row"),
    ], className="header"),

    html.Div([
        html.Div(dcc.Graph(figure=fig_skills), className="chart-card"),
        html.Div(dcc.Graph(figure=fig_county), className="chart-card"),
        html.Div(dcc.Graph(figure=fig_salary), className="chart-card"),
        html.Div(dcc.Graph(figure=fig_companies), className="chart-card"),
    ], className="chart-grid"),

    html.Div([
        html.P("Snapshot captured 20 June 2026, from the first page of results across 8 role/location searches on IrishJobs.ie. Not a complete or historical view of the market - see README for methodology."),
        html.P("Built with Python, Playwright, Pandas & Dash", className="footer-credit"),
    ], className="footer"),

])

if __name__ == "__main__":
    app.run(debug=True)