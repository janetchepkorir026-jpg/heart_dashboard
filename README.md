# Framingham Heart Study Dashboard

A three-page Streamlit dashboard for exploratory analysis of the bundled `fhs.csv` dataset. The dataset loads automatically when the app starts. **Users are not asked to upload a file or enter observations manually.**

## The three pages

1. **Overview** (`pages/1_Overview.py`): participant count, baseline age and BMI, CHD summary, age distribution, sex distribution, and a dataset snapshot.
2. **Risk Factors** (`pages/2_Risk_Factors.py`): BMI, blood pressure, cholesterol, glucose, smoking, diabetes, blood-pressure medication, and comparisons across examinations 1, 2, and 3.
3. **Outcomes & Trends** (`pages/3_Outcomes_and_Trends.py`): recorded CHD, CVD, stroke, death, angina, myocardial infarction and hypertension outcomes, sex comparisons, follow-up-time distributions, and data completeness.

## Project structure

```text
framingham-heart-study-dashboard/
├── app.py
├── utils.py
├── requirements.txt
├── README.md
├── data/
│   └── fhs.csv
└── pages/
    ├── 1_Overview.py
    ├── 2_Risk_Factors.py
    └── 3_Outcomes_and_Trends.py
```

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

The app automatically reads `data/fhs.csv`. Keep the `data` folder in the project directory. The user does not need to upload data or type records into the app.

## Deploy using GitHub and Streamlit Community Cloud

1. Create a GitHub repository for this project.
2. Upload the project files and folders, including `data/fhs.csv`.
3. Commit the files to the `main` branch.
4. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
5. Choose **Create app**, select your repository and `main` branch, and set the main file path to `app.py`.
6. Deploy. Streamlit will install packages from `requirements.txt`; the app will load `data/fhs.csv` automatically.

### Important data-sharing note

The CSV includes health-related measurements and outcomes, even though the participant identifier appears coded. Before placing it in a GitHub repository, confirm that you are authorised to share this dataset. A **private repository** is the safer default when the data is not intended for public distribution. If you make the repository private, ensure your Streamlit deployment has access to it.

## Notes on interpretation

- This is an educational exploratory dashboard, not a diagnostic or clinical decision-support tool.
- The app does not replace missing values or make individual medical predictions.
- Outcome percentages describe records marked `Yes` among valid `Yes`/`No` values in the source data.
- Follow-up-time columns are displayed as stored. The app does not fit survival models or infer event/censoring status beyond the supplied data.
