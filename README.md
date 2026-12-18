# PlayStation Sales Analysis

An exploratory data analysis of PlayStation game sales and review scores across the PS3, PS4 and PS5 consoles. The project loads a CSV dataset into MongoDB, cleans it, answers five analytical questions with MongoDB queries, and visualises the results with Python.

## Overview

| Item | Detail |
|---|---|
| Dataset | [PlayStation Sales and Metadata (PS3, PS4, PS5)](https://www.kaggle.com/datasets/gvidalguiresse/playstation-sales-and-metadata-ps3ps4ps5) on Kaggle |
| Database | MongoDB (local instance) |
| Language | Python |
| Libraries | pandas, NumPy, Matplotlib, seaborn, PyMongo |
| Output | Jupyter notebook export with charts (`playstation_analysis.html`) and an equivalent script (`playstation_analysis.py`) |

## Method

1. **Import.** `Ps_Sales.csv` is read with pandas, converted to JSON records and inserted into the `Games` collection of a MongoDB database.
2. **Cleaning.** The records are read back from MongoDB. Missing numeric values (regional and total sales, user rating, rating count, Metacritic score) are set to 0, and missing categorical values (publisher, developer, genres, platforms) are set to `Unknown`. Duplicate games are removed by title.
3. **Overview.** Sample rows, summary statistics, and counts of unique publishers, developers and consoles.
4. **Analysis.** Five questions are answered with MongoDB aggregation pipelines or queries, each paired with a chart.

## Analysis

| # | Question | Approach | Chart |
|---|---|---|---|
| 1 | How many games does each console have? | Group by console and count | Bar chart |
| 2 | Which publishers have the highest total sales? | Group by publisher, sum total sales, top 10 | Bar chart |
| 3 | Which are the best-selling games? | Sort by total sales, top 15 | Bar chart |
| 4 | How are sales distributed by region? | Sum North America, PAL (Europe), Japan and other sales | Pie chart |
| 5 | How do critic and user ratings compare for the top-rated games? | Filter games with a Metacritic score and a user rating, sort by Metacritic, top 15 | Grouped bar chart |

## Findings

- PS4 has the largest game library of the three consoles.
- Rockstar Games leads in publisher sales, driven mainly by Grand Theft Auto V.
- Grand Theft Auto V is the best-selling game across several PlayStation platforms.
- Europe (the PAL region) generates the highest sales of the four regions.
- Critically acclaimed games also tend to receive strong user ratings.

The charts and tables supporting these findings are in `playstation_analysis.html`.

## Repository Contents

```
playstation_analysis.html    Rendered notebook with code, tables and charts
playstation_analysis.py      The same analysis as a Python script
requirements.txt             Python dependencies
```

## Running the Analysis

**Prerequisites**
- Python 3.9 or later
- A running MongoDB server on `localhost:27017`
- The dataset file `Ps_Sales.csv`, downloaded from the Kaggle page linked above and placed in the project folder. It is not included in this repository; see the dataset page for its terms of use.

**Setup and run**

```bash
pip install -r requirements.txt
python playstation_analysis.py
```

The script creates a database named `playstation_sales` and replaces the contents of its `Games` collection on every run. Chart windows open in sequence; close each one to continue.

## Limitations

- The analysis is descriptive. It reports totals and rankings and does not test hypotheses or model relationships.
- Missing sales and rating values are replaced with 0 rather than excluded, which affects averages and rankings that include those rows.
- Duplicates are removed by game title, so a game released on several consoles is kept once, under the first record found.
- The dataset is a third-party compilation; figures are as published and have not been independently verified.

## Disclaimer

Developed for educational purposes. Game titles and publisher names are the property of their respective owners.
