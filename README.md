# Airbnb Data Analytics — Streamlit

An interactive Streamlit version of the Airbnb mini project. It includes the cleaning workflow, exploratory analysis views, sidebar filters, interactive Plotly charts, and a cleaned-data download button.

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

5. Upload `Airbnb_Open_Data.csv` using the upload control in the sidebar.

## GitHub

Upload only:
- `app.py`
- `requirements.txt`
- `README.md`

Do **not** upload the large CSV dataset. The app has a CSV upload control, so the dataset can be selected when the app is running.

## Deploy on Streamlit Community Cloud

1. Push the three files above to a GitHub repository.
2. Open Streamlit Community Cloud and connect the repository.
3. Select `app.py` as the main file.
4. Deploy, then upload the CSV in the app sidebar.

The CSV is read into the running app session and is not stored in the Git repository.
