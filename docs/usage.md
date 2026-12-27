# Usage

## Milestone 2 chatbot

Run `python -m app.main`, enter a performance-testing question, and type `exit` to stop.

Example questions:

- What is performance testing?
- Explain Little's Law.
- What is the difference between load and stress testing?

Start the backend with `uvicorn app.api:app --reload`, then start Streamlit
with `streamlit run frontend\streamlit_app.py`.

Use Knowledge Base to upload PDF/TXT files and ask document questions. Use
Report Analyzer for a CSV summary and trends. Use Report Comparison to upload
baseline and current CSV reports.
