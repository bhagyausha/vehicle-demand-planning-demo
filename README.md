# Vehicle Demand Planning Demo

Live demo: https://vehicle-demand-planning-demo.streamlit.app/

This is a small portfolio project I built to show how I think about demand planning, operational constraints, and data-driven decision-making in an automotive/operations context.

The project uses fully synthetic data. It is not connected to any company data, internal process, or confidential information. I created it only as a learning and demonstration project.

## Why I built this

I wanted to create a practical mini case that goes beyond a normal resume and shows how I approach planning problems.

In real operations, planning is not only about forecasting demand. It also requires understanding production capacity, logistics limits, regional priorities, data quality, and how changes in one part of the plan can affect the rest of the business.

This demo is my attempt to bring those ideas together in a simple and transparent way.

## What the demo shows

The app simulates a vehicle demand planning scenario with synthetic EMEA-style market data. It helps answer questions such as:

- Which regions have the highest demand?
- Where do supply or logistics constraints create gaps?
- How should available vehicle volume be allocated?
- How does the plan change when demand or capacity changes?
- Where should a planning team focus attention first?

## Main features

- Synthetic demand and capacity data
- Python-based allocation and planning logic
- Production and logistics constraint handling
- Demand gap and fulfilment analysis
- Plan stability and scenario comparison
- SQL-style reporting examples
- Data quality checks
- Streamlit dashboard for interactive review

## Tech stack

- Python
- Streamlit
- Pandas
- NumPy
- SciPy
- SQL-style reporting logic

## Project structure

```text
app.py                 # Streamlit app
generate_data.py       # Creates synthetic planning inputs
optimizer.py           # Allocation and planning logic
sql_reporting.py       # Reporting-style summaries
requirements.txt       # Python dependencies
data/                  # Synthetic sample data
sql/                   # Example SQL queries
docs/                  # Optional supporting notes
```

## How to run locally

Clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/vehicle-demand-planning-demo.git
cd vehicle-demand-planning-demo
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

## Important note

This project is an independent portfolio demo using synthetic data only.

It is not affiliated with, endorsed by, or based on confidential information from any company. The goal is to demonstrate my thinking around demand planning, constraint-based allocation, Python reporting logic, and operations analytics.

## What I wanted to demonstrate

Through this project, I wanted to show:

- My interest in planning and operations analytics
- My ability to connect business constraints with data logic
- My hands-on Python and dashboarding skills
- My motivation to learn role-specific concepts
- My ability to create a clear, recruiter-friendly project from scratch

## About me

I am Bhagyalakshmi Ushakumari, an Operations Analytics / Data & Automation professional with experience in Python, SQL, ETL pipelines, reporting dashboards, forecasting, and workflow automation.

I am especially interested in roles where data, operations, planning, and execution come together.
