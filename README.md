<div align="center">

# 🚦 Road Safety Explorer

**Explore road accident trends, city comparisons, and fatality patterns across India.**

An interactive dashboard that turns three collected datasets into focused analyses, visual comparisons, and downloadable results.

`Python` · `pandas` · `NumPy` · `Streamlit` · `Plotly` · `Matplotlib` · `Seaborn`

[🏠 Dashboard pages](#dashboard-pages) · [📸 Screenshots](#screenshots) · [🚀 Run locally](#run-locally) · [🗂️ Data and sources](#data-and-sources)

</div>

![Overview page of the Road Safety Explorer dashboard](assets/screenshots/overview.jpg)

---

<a id="project-questions"></a>

## 🎯 Project questions

| Explore | Question |
| --- | --- |
| 📈 State trends | Where is the reported road-accident burden concentrated, and how has it changed by state/UT? |
| 🏙️ City comparison | Which listed cities recorded the largest changes in accidents, injuries, and deaths between 2023 and 2024? |
| 🛵 Fatalities by mode | How are reported 2024 fatalities distributed across cities and mode categories? |

The project follows a complete workflow: **cleaning → preprocessing → EDA → interactive dashboard**.

<a id="dashboard-pages"></a>

## 🧭 Dashboard pages

| Page | Coverage | What you can explore |
| --- | --- | --- |
| 🏠 **Overview** | Project datasets | Project questions, reporting coverage, calculated findings, and links to each analysis |
| 📈 **State trends** | 2018–2024 | State/UT selection, annual trends, snapshot KPIs, rankings, and deaths per 100 accidents |
| 🏙️ **City comparison** | 2023 versus 2024 | Same-city KPI changes, rankings, increases/decreases, and count/percentage views |
| 🛵 **Fatalities by mode** | 2024 | City and mode selections, mode shares, a city-by-mode heatmap, and fatality counts |

<a id="screenshots"></a>

## 📸 Screenshots

Expand a view to see the running application with the supplied datasets.

<details>
<summary><strong>📈 State trends — filters, KPIs, and charts</strong></summary>

![State trends page with year and state filters and KPI cards](assets/screenshots/state-trends.jpg)

![State trend chart and snapshot ranking detail](assets/screenshots/state-charts.jpg)

</details>

<details>
<summary><strong>🏙️ City comparison — rankings and yearly changes</strong></summary>

![City comparison page showing 2024 KPIs and changes from 2023](assets/screenshots/city-comparison.jpg)

</details>

<details>
<summary><strong>🛵 Fatalities by mode — counts, shares, and city heatmap</strong></summary>

![Fatalities by mode page with filtered KPIs and mode comparison](assets/screenshots/fatalities-by-mode.jpg)

![Heatmap of reported fatality counts by city and mode](assets/screenshots/mode-heatmap.jpg)

</details>

<a id="features"></a>

## ✨ Features

| Feature | What it does |
| --- | --- |
| ⚡ Cached loading | Reuses loaded data and refreshes the cache when a processed file changes |
| 🎛️ Interactive filters | Lets users choose reporting periods, places, metrics, and mode categories |
| 📊 KPI cards and charts | Shows headline counts, comparisons, and interactive Plotly visualizations |
| 💡 Dynamic insights | Updates the explanatory text to match the current selection |
| 📥 Preview and export | Displays matching records and downloads them as CSV |
| 📂 Optional uploads | Accepts processed CSVs with matching required columns |
| 🧭 Smooth navigation | Connects four pages with subtle entry animations and hover transitions |
| ♿ Reduced-motion support | Disables decorative movement when the browser requests it |

---

<a id="run-locally"></a>

## 🚀 Run locally

Open a terminal in the project folder. Use the same Python interpreter to install dependencies and run the app.

**1. Create a virtual environment**

```powershell
python -m venv .venv
```

**2. Install the dependencies**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**3. Start the dashboard**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit, normally `http://localhost:8501`.

The landing page is **Overview**. Keep the three processed CSVs in `Data/Processed`. If the environment is already configured, run only the final command.

<a id="project-structure"></a>

## 🗃️ Project structure

```text
Road-Accident proj/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
├── pages/
│   ├── overview.py
│   ├── state_trends.py
│   ├── city_comparison.py
│   └── fatalities_by_mode.py
├── src/
│   ├── data_loader.py
│   └── style.py
├── Data/
│   ├── Raw/
│   └── Processed/
│       ├── cleaned_sources/
│       ├── state_road_accidents_2018_2024.csv
│       ├── city_trends_2023_2024.csv
│       └── city_fatalities_by_mode_2024.csv
├── notebooks/
│   ├── 01_clean_three_sources.ipynb
│   ├── 02_preprocess_three_sources.ipynb
│   └── 03_road_accident_eda.ipynb
├── assets/
│   └── screenshots/
└── docs/
    └── overview-readme-plan.md
```

---

<a id="data-and-sources"></a>

## 🗂️ Data and sources

The application uses three collected CSVs. Their original files are linked below.

### 📄 Raw files

| Source file | How it is used |
| --- | --- |
| [cases-reported-persons-injured-and-died.csv](Data/Raw/cases-reported-persons-injured-and-died.csv) | Filtered to Road Accidents and organized into state-year observations |
| [road-accidents-2024-cities-accidents-fatalities.csv](Data/Raw/road-accidents-2024-cities-accidents-fatalities.csv) | Report totals are removed; 2023/2024 measures become city-year records |
| [road-accidents-2024-cities-fatalities-mode.csv](Data/Raw/road-accidents-2024-cities-fatalities-mode.csv) | The report total is removed; mode columns become city-mode records |

### 🧾 Processed tables

| Table | One row represents | Records | Main columns |
| --- | --- | ---: | --- |
| State road accidents | One state/UT and year | **249** | `state`, `state_code`, `year`, `accidents`, `persons_injured`, `persons_killed` |
| City trends | One city and year | **100** | `city`, `year`, `accidents`, `persons_killed`, `persons_injured`, `deaths_per_100_accidents` |
| City fatalities by mode | One city, year, and mode | **450** | `city`, `year`, `mode`, `persons_killed` |

### 📓 Notebook workflow

Run the notebooks in this order when rebuilding processed data:

1. **Cleaning** — `01_clean_three_sources.ipynb` tidies headers, text, and numeric fields. Intermediate files go to `Data/Processed/cleaned_sources`.
2. **Preprocessing** — `02_preprocess_three_sources.ipynb` selects road accidents, removes report totals where needed, and reshapes the analysis tables.
3. **EDA** — `03_road_accident_eda.ipynb` profiles the processed tables and explores trends and comparisons.

The dashboard reads the processed CSVs directly.

<a id="findings"></a>

## 🔎 Findings from the supplied datasets

- **📍 State snapshot:** Uttar Pradesh records **22,923 people killed in 2024**, the highest count among the reporting states/UTs in the state dataset.
- **🏙️ Listed-city comparison:** accidents rise from **81,144 in 2023** to **82,127 in 2024**, a **1.2% increase** across the same 50 listed cities. People killed decrease from **17,255** to **17,186**, approximately **0.4%**.
- **🛵 Mode breakdown:** two-wheelers account for **7,909 of 17,186 fatalities** in the listed-city mode table for 2024, approximately **46.0%**.

<a id="metric-definitions"></a>

## 📐 Metric definitions

| Metric | Calculation or meaning |
| --- | --- |
| **Accidents** | Reported accident count within the displayed scope |
| **People killed / injured** | Counts of people, rather than numbers of fatal/injury accidents |
| **Count change** | Current-year count minus previous-year count |
| **Percentage change** | `(current - previous) / previous × 100`; unavailable when the baseline is missing or zero |
| **Deaths per 100 accidents** | `people killed / accidents × 100`; unavailable when accidents are missing or zero |
| **Mode share** | Mode fatalities divided by fatalities across the selected cities and modes, multiplied by 100 |
