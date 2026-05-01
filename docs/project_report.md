# Project Report

## Analysis of Europe's Top 5 Football Leagues via Web Scraping

**Author:** Rodrigo Pinto Aguilera

---

## 1. Introduction

This project covers the extraction, cleaning and analysis of player data from Europe's five major football leagues: the **Premier League** (England), **La Liga** (Spain), **Serie A** (Italy), the **Bundesliga** (Germany), and **Ligue 1** (France). The goal is to build a custom dataset from scratch that can be used to answer sporting, economic and demographic questions framed around player performance and league economics.

The data source is [footystats.org](https://footystats.org/es/), a portal that aggregates football player statistics (personal data, performance per season, historical market values, etc.) but does not offer a public API. For this reason, a **web scraping** strategy with Selenium was used to obtain the information directly from the browser.

The project pipeline is split into three clearly defined stages:

1. **Scraping:** automated data extraction from footystats.org and saving to JSON files.
2. **Cleaning and transformation:** moving from JSON to a tabular format (Excel), with value and type normalization.
3. **Analysis:** formulating and answering analytical questions on the cleaned data through a Jupyter Notebook.

---

## 2. Goals

- Build a custom dataset with up-to-date information on players from Europe's top five leagues.
- Collect both **personal data** (name, club, position, nationality, age, salary, dominant foot, height, weight) and **per-season performance statistics** (goals, assists, fouls, aerial duels, clearances, etc.) along with **historical market values** (from 2020 to 2024).
- Design a reproducible process so the scraping and cleaning steps can be re-run in the future.
- Pose interesting analytical questions on the resulting dataset and answer them with the support of visualizations.

---

## 3. Technologies used

| Technology | Purpose |
|---|---|
| **Python 3** | Main project language |
| **Selenium** | Browser automation for the scraping |
| **pandas** | Tabular data manipulation |
| **NumPy** | Numerical operations and null handling |
| **openpyxl** | Excel reading and writing |
| **Matplotlib** and **Seaborn** | Visualizations for the analysis |
| **Jupyter Notebook** | Environment for exploratory analysis |
| **JSON / Excel (.xlsx)** | Intermediate and final storage formats |

---

## 4. Stage 1: Web scraping

### 4.1. Extraction strategy

footystats.org has a natural hierarchical structure for navigation: league → team → player → season. The scraping script (`scraping.py`) replicates that same structure through a set of chained functions, each responsible for one level:

- `iniciar_web()`: opens the browser and loads the footystats homepage.
- `barra_busqueda()` and `buscar_liga()`: locate the website's search bar and type the target league's name character by character (this is required to trigger the autocomplete dropdown).
- `liga_por_liga()`: iterates over the list of the five target leagues.
- `equipo_por_equipo()`: within a league, walks through every team one by one.
- `jugador_por_jugador()`: within a team, walks through the squad and opens each player's profile.
- `estadisticas()`: orchestrates the collection of personal data, market values and per-season statistics for the current player.

### 4.2. Notable technical decisions

Several issues were identified during the implementation that required specific solutions:

- **Explicit waits:** `WebDriverWait` is used together with `expected_conditions` (presence, clickability) to avoid errors caused by elements that have not yet loaded into the DOM.
- **50% zoom via JavaScript:** the table containing every team in a league must be visible on screen for Selenium to interact with it, so `document.body.style.zoom='50%'` is executed before iterating.
- **Index-based iteration instead of element-based:** when entering a player's detail page and going back with `driver.back()`, references to previously located elements become invalidated (*stale element*). Instead of iterating over the element list, the script iterates over indices and re-locates the element on each pass.
- **Pop-up ad handling:** the site occasionally displays a footer ad; the script tries to dismiss it defensively without aborting if it does not appear.
- **Up to 5 historical seasons:** for each player, up to five seasons are collected, but the script handles the case of younger players with shorter histories.
- **Fault tolerance:** most operations are wrapped in `try/except` blocks so that a single error on one player does not stop the entire process.

### 4.3. Scraping output

The process produces two JSON files:

- **`stats.json`**: a list of dictionaries with each player's personal data and per-season statistics.
- **`valores.json`**: a list of dictionaries with each player's name and a sub-dictionary holding their annual market values (2020–2024).

Data was collected for **1,636 players** across the five leagues.

---

## 5. Stage 2: Data cleaning and transformation

### 5.1. From JSON to Excel (`01_json_to_excel.py`)

The first step of the cleaning pipeline converts the two JSON files into a single Excel workbook with two sheets (`Player_Stats` and `Player_Values`). The main challenge is the statistics sheet: each player can have a different number of seasons and statistics, so the script first sweeps the data to identify **every unique (statistic, season) combination**, and then builds a wide matrix where each row is a player and each column is a specific statistic-season pair. Cells without information are left blank.

### 5.2. Statistics cleaning (`02_clean_stats.py`)

The following transformations are applied to the `Player_Stats` sheet:

- **Removal of columns with more than 80% null values**, generated by statistics that very few players have on record.
- **Name cleaning:** the website appends the suffix "Estad." to the name, which is removed.
- **Position normalization:** English labels (`Midfielder`, `Defender`, `Forward`, `Goalkeeper`) are translated into Spanish, and compound positions (for example, "Delantero - Extremo Izquierdo") are collapsed into the main role ("Delantero").
- **Age and date of birth split:** the website returns age as `31 (28/7/1993)`. This is split into two separate columns: `edad` (numeric) and `fecha_de_nacimiento` (datetime).
- **Annual salary:** the `€` symbol and commas are removed, and the value is cast to numeric.
- **Bulk removal of unwanted columns** by season: redundant or analytically irrelevant statistics are dropped (missed penalties, crosses, won aerial duels, etc.).
- **Conversion of text statistics to numeric:** entries like "89 minutes per match" are reduced to the number; values such as `No registrado` or `No Pens` are converted to null.
- **Conversion of "X/Y" ratios to decimals:** for example, `5/10` becomes `0.5`.
- **Conversion of percentages:** `25%` becomes `0.25`.
- **Semantic column rename:** columns ending in `_per_90_min` are renamed to `_en_carrera`, and `_total` columns become `_esta_temporada`, which more accurately reflects what those values actually mean on the source website.
- **Duplicate removal** by player name.

### 5.3. Market value cleaning (`03_clean_values.py`)

The following operations are performed on the `Player_Values` sheet:

- Removal of the "Estad." suffix from the name.
- **Conversion of monetary values to numeric:** the website expresses them as `€100 mil.` (millions) or `€500 k` (thousands), and they are turned into integers (100,000,000 and 500,000 respectively). Dashes (`€-`) become null.
- Duplicate removal.

The final result is the file **`jugadores_limpios.xlsx`** with two sheets ready for analysis.

---

## 6. Stage 3: Analysis and questions

The analysis is laid out in the **`analisis_preguntas.ipynb`** notebook, which poses five main questions and two extra ones. Each question includes a brief introduction, the analysis code with its visualizations, and a written conclusion.

### Question 1: Which league spends the most on salaries, and which position is most valued in each league?

Aggregated wage spend, broken down by position, is compared across the five leagues. The **Premier League** leads salary investment by a wide margin, while **Ligue 1** comes in as the lowest-paying league. The most economically valued position across every league is the **forward**, but the second most valued role varies: the Premier League and Serie A reward midfielders, whereas the Bundesliga and La Liga value goalkeepers more highly.

### Question 2: How has market value evolved across positions in the 5 leagues?

The evolution of market value by position and league between 2020 and 2024 is examined. The Premier League dominates across every position and every year. Overall, **forwards** are the most valued group, followed by **midfielders**; **defenders** and **goalkeepers** trail behind. There is a general upward trend in market value across the period, particularly accentuated in attacking positions.

### Question 3: How are fouls committed distributed across weight ranges across all seasons?

Players are bucketed into weight ranges (0–60, 60–70, 70–80, 80–90 and 90–100 kg) and box plots are used to study the distribution of fouls committed. The middle ranges (70–80 and 80–90 kg) show the largest spread and the highest outliers, while the lightest and heaviest groups have more compact distributions. The conclusion is that there is a moderate but nonlinear correlation between weight and propensity to commit fouls.

### Question 4: What is the average price of players by position and dominant foot?

Market value is cross-tabulated against position and dominant foot. **Left-footed players** show a higher average valuation among forwards and goalkeepers, which aligns with the common football intuition that left-footedness is a scarce, valued trait. For midfielders and defenders the effect of dominant foot is milder, although there is a slight edge for ambidextrous players.

### Question 5: Which statistic has the largest impact on market value by position and year?

Using correlation matrices between each statistic and market value, broken down by position and year, the metrics most strongly tied to economic value are identified:

- **Forwards:** goals scored is consistently the metric with the strongest positive correlation across every year. They are followed by shots on target, xG and direct goal contributions (assists).
- **Midfielders:** both attacking metrics (goals, assists, key passes) and creative metrics matter.
- **Defenders and goalkeepers:** defensive metrics such as clean sheets, clearances and interceptions explain market value best.

### Extra question 1: Which teams have the highest average market value per player in each league?

The mean per-player value is computed for each team. The Bundesliga is led by FC Bayern Munich; La Liga by Real Madrid and FC Barcelona; Ligue 1 stands out with Paris Saint-Germain by a wide margin; the Premier League is led by Arsenal, Manchester City and Liverpool; and Serie A is topped by Internazionale, followed by AC Milan and Juventus.

### Extra question 2: How does a defender's weight affect their defensive performance?

The relationship between defenders' weight and three defensive metrics is examined: duels won, clearances and tackles. **Duels won** show no relevant differences across weight ranges. For **clearances**, performance increases with weight, which makes sense given the role of aerial play. For **tackles**, however, lighter players show better averages, suggesting that the agility associated with lower weight is an advantage on this aspect of the game.

---

## 7. Limitations and possible improvements

- **Dependence on the website's structure:** XPath-based scraping is fragile to changes in the footystats DOM. A future refactor could use more stable CSS selectors or detect breakpoints.
- **Speed:** the scraping is sequential and `time.sleep()` slows it down further; it could be parallelized or replaced with finer-grained explicit waits.
- **Coverage:** the dataset is limited to the players on each squad at the moment of scraping. A periodic version would let us track how the market evolves over time.
- **Predictive analysis:** the questions answered are essentially descriptive. A natural next step would be to train predictive models (for example, predicting market value from in-game statistics).
- **Cross-validation against other sources:** comparing market values with Transfermarkt, or salaries with Capology, would strengthen the dataset.

---

## 8. Conclusions

The project shows that, starting from a website without an API, it is possible to build a rich and consistent dataset on Europe's top five leagues. The decisions taken at each stage —defensive scraping with explicit waits, exhaustive type cleaning, analysis structured around questions— make the process reproducible and extensible.

The analysis confirms several intuitions familiar to football fans —the economic dominance of the Premier League, the premium placed on forwards and on left-footed players— and surfaces some less obvious findings, such as the relationship between weight and defensive playing style. Beyond the specific results, the real value of the project lies in having built a complete data pipeline, from source to conclusion, on top of which new questions can keep being asked in the future.
