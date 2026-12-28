# CST1510 Data App

A Streamlit app for exploring technology datasets in three streams: AI and Data Science, Cybersecurity, and IT. Built(made) for CST1510 Coursework 2.

**Live app:** https://cst1510cw2-rqbtnm2hgshg3m5wto5fyf.streamlit.app/

## Features

- Register and log in, with passwords hashed using bcrypt
- View, search, filter and sort records
- Dashboard with statistics and Plotly charts
- Add, edit and delete records
- Ask AI questions about the selected dataset

## Install

You need Python 3.14.8 and Git.

```bash
git clone https://github.com/sriya0109/CST1510_CW2
cd "C:\Users\sriya\OneDrive\Documents\University\Semester-1\CST1510_CW2"
python -m venv .venv
```

Activate the environment:

- Windows: `.venv\Scripts\activate`
- macOS or Linux: `source .venv/bin/activate`

Then install the packages:

```bash
pip install -r requirements.txt
```

## Run

Load the data, then start the app:

```bash
python load_data.py
streamlit run Home.py
```

Running `load_data.py` again replaces the dataset tables, so edits made in the app are lost.

To download a fresh `DATA/raw.csv` first, run `python fetch_data.py`.

### Ask AI key (optional)

Create `.streamlit/secrets.toml` containing:

```toml
AI_API_KEY = "your-key-here"
```

Never commit this file.

## Structure

```text
Home.py              Login, registration and dataset selection
pages/               Data, Dashboard, Manage and Ask AI pages
app_model/           Database, users, UserManager, records, session, AI and styling code
tests/               Automated tests
styles/style.css     Custom styling
DATA/                CSV files and the local database
fetch_data.py        Downloads data from an API
load_data.py         Loads the CSV files into SQLite
auth.py              Week 9 terminal version of login
requirements.txt     Python packages
```

## Data sources

- `raw.csv`: COVID-19 country data from https://disease.sh
- `cybersecurity.csv`: Kaggle, https://www.kaggle.com/datasets/dhrubangtalukdar/cybersecurity-threat-detection-dataset
- `employee_data.csv`: Kaggle, https://www.kaggle.com/datasets/abhayayare/employee-data-simulation-it-industry

## Tests

From the project folder:

```bash
python -m pytest
```

The tests cover registration, login, password rules, adding and deleting records, SQL injection text, table name checks and the AI reply (using a fake client).

## Acknowledgements

GenAI tools helped with understanding and learning about a few unfamiliar concepts of python that were used in the code for this program and other new concepts such as CSS. 