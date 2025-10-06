# CORD-19 Beginner Analysis & Streamlit App

This project provides a simple, beginner-friendly workflow to analyze the CORD-19 `metadata.csv` and visualize insights via a Streamlit app.

## Project Structure

- `data/` — place `metadata.csv` here
- `src/explore_cord19.py` — load, clean, explore, and save plots
- `app/streamlit_app.py` — interactive Streamlit app
- `outputs/` — generated figures/outputs

## Setup (Windows, PowerShell)

1) Create and activate a virtual environment
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Install dependencies
```
pip install -r requirements.txt
```

3) Get the dataset
- Download `metadata.csv` from Kaggle CORD-19 dataset.
- Put the file at `data/metadata.csv`.

If `data/` does not exist, create it first.

## Run the analysis script
```
python src/explore_cord19.py --metadata_path data/metadata.csv --out_dir outputs
```
This will:
- Load and clean data
- Create plots in `outputs/`

## Run the Streamlit app
```
streamlit run app/streamlit_app.py
```
Then open the local URL shown in the terminal.

## Git and GitHub (Submission)
Initialize a Git repository, make your first commit, and push to GitHub:

```
git init
git add .
git commit -m "Initial commit: CORD-19 beginner analysis and Streamlit app"

# Create a new empty repo on GitHub named Frameworks_Assignment, then:
git branch -M main
git remote add origin https://github.com/<your-username>/Frameworks_Assignment.git
git push -u origin main
```

After updating your analysis or app, commit and push again:
```
git add -A
git commit -m "Update analysis and visuals"
git push
```

## What the analysis includes
- Dimensions, dtypes, missing values summary
- Columns standardized (`publish_time` -> datetime, `year` extracted)
- Simple features (e.g., title word count)
- Counts by year, top journals, source distribution
- Word cloud of titles

## Notes
- Start with a smaller subset if `metadata.csv` is too large (e.g., `nrows=50000`).
- See inline comments for explanation.

## Contributing / Submitting
- Ensure your repo is named `Frameworks_Assignment` and push to GitHub.
- Include the generated plots and code.
- Submit the repository URL as instructed.

