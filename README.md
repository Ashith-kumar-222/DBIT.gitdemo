# College Management & Analytics Dashboard

A five-module Streamlit mini project with a demo login, sales analytics, student profiles, student feedback, and an image gallery.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Demo login

- Username: `admin`
- Password: `college123`

The login is a classroom demo gate, not production authentication. Profiles, feedback, and gallery items are held in Streamlit session state and reset when the session ends. Sales data starts from `sales.csv`; an uploaded CSV should contain `Product`, `Category`, `Region`, `Units`, `Revenue`, and `Date` columns.
