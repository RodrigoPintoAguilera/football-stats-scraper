# ⚽ Analysis of Europe's Top 5 Football Leagues

A **web scraping, cleaning and analysis** project on the players from the **Premier League, La Liga, Serie A, Bundesliga and Ligue 1**, covering both their on-pitch statistics and their market values over the last five years (2020–2024).

The data was scraped from [footystats.org](https://footystats.org/es/) using Selenium, cleaned and transformed with pandas, and analyzed in a Jupyter Notebook that poses and answers 7 questions about economics and performance in European football.

> ⚠️ **Heads-up on the scraping script**
>
> The scraping was performed at the end of 2025. Since then, footystats.org has been redesigned, so the XPath selectors used in `scraping.py` may no longer match the current DOM and the script is likely to fail or return incomplete data if run today. The cleaning and analysis stages still work end-to-end on the JSON / Excel files already included in the repo. Adapting the selectors to the new layout would be enough to bring the scraper back to life.

> 📄 **Full project report:** [`docs/project_report.md`](docs/project_report.md) ([PDF version](docs/project_report.pdf))

---

## 🛠️ Tech stack

- **Python 3** · **Selenium** (scraping) · **pandas** + **NumPy** + **openpyxl** (cleaning)
- **Jupyter Notebook** + **Matplotlib** + **Seaborn** (analysis and visualization)

---

## 📁 Project structure

```
.
├── 1_scraping/
│   ├── scraping.py              # Main Selenium scraping script
│   └── output/
│       ├── stats.json           # Personal data + per-season statistics
│       └── valores.json         # Historical market values (2020-2024)
│
├── 2_data_cleaning/
│   ├── 01_json_to_excel.py      # JSON → Excel (raw)
│   ├── 02_clean_stats.py        # Player_Stats sheet cleaning
│   ├── 03_clean_values.py       # Player_Values sheet cleaning
│   └── output/
│       ├── jugadores_sin_limpiar.xlsx
│       └── jugadores_limpios.xlsx
│
├── 3_analysis/
│   └── analisis_preguntas.ipynb # Notebook with the 7 questions and answers
│
├── docs/
│   ├── project_report.md        # Full report (also as PDF)
│   ├── project_report.pdf
│   ├── scraping_notes.pdf       # Detailed notes on the scraping stage
│   └── presentation.pdf         # Project presentation
│
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🚀 How to reproduce the project

### 1. Clone and install dependencies

```bash
git clone https://github.com/<your-username>/analisis-top5-ligas-europeas.git
cd analisis-top5-ligas-europeas

python -m venv .venv
source .venv/bin/activate     # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> Selenium needs the Chrome driver. From Selenium 4.6 onwards it is managed automatically, but make sure you have **Google Chrome** installed.

### 2. Run the pipeline

```bash
# 1. Scraping (takes several hours)
cd 1_scraping
python scraping.py

# 2. Cleaning
cd ../2_data_cleaning
python 01_json_to_excel.py
python 02_clean_stats.py
python 03_clean_values.py

# 3. Analysis
cd ../3_analysis
jupyter notebook analisis_preguntas.ipynb
```

> 💡 **Shortcut:** the generated files (`.json` and `.xlsx`) are already in the repo inside the `output/` folders, so you can jump straight to the notebook if you only want to explore the analysis.

---

## ❓ Questions explored

1. Which league spends the most on salaries, and which position is most valued in each league?
2. How has market value evolved across positions in the 5 leagues?
3. How are fouls committed distributed across player weight ranges?
4. What is the average price of players by position and dominant foot?
5. Which statistic has the largest impact on market value by position and year?
6. *(Bonus)* Which teams have the highest average market value per player in each league?
7. *(Bonus)* How does a defender's weight affect their defensive performance?

The reasoned answers and their visualizations live in the notebook and are summarized in the [project report](docs/project_report.md).

---

## 📊 About the data

- **1,636 players** scraped from the 5 major European leagues.
- For each player: personal data (club, position, nationality, age, salary, foot, height, weight), statistics per season (up to 5 seasons: 2020/21–2024/25) and annual market value (2020–2024).
- Original source: [footystats.org](https://footystats.org/es/).

---

## 👤 Author

**Rodrigo Pinto Aguilera**

---

## 📝 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.
