# Equity Momentum Analyzer: Sector Risk-Adjusted Performance

![Momentum Space Exhibit](charts/momentum_space.png)
![Performance Chart](charts/performance_chart.png)

A quantitative equities framework designed to ingest institutional ETF holding data, evaluate constituent relative strength, and isolate structural momentum anomalies. This engine calculates risk-adjusted momentum scores across multiple time horizons, providing a clear statistical hierarchy of sector leaders and laggards.


## 📂 Repository Structure

```text
├── .venv/                      # Local virtual environment
├── charts/
│   ├── momentum_space.png      # Risk vs Return scatter plot output
│   └── performance_chart.png # Benchmark-relative cumulative growth chart
├── data/
│   ├── xfor2.xlsx              # Raw ETF holdings export (Historical)
│   └── xfor3.xlsx              # Raw ETF holdings export (Current)
├── .gitignore                  # Prevents committing local data caches & venv
├── momentum.py                 # Core momentum scoring engine & visualization script
├── parser.py                   # Data pipeline: Excel ingestion to JSON mapping
├── README.md                   # Project documentation
├── requirements.txt            # Project library dependencies
└── weights.json                # Decoupled dynamic configuration for asset weights
```

📊 Overview
This project establishes a robust data pipeline that transforms raw institutional ETF data into an actionable analytics dashboard. By parsing Excel-based constituent weights into a dynamic JSON configuration, the engine fetches live pricing via yfinance to compute annualized volatility, cumulative returns, and composite momentum scores for every underlying asset relative to its benchmark.

🛠 Features
Dynamic Data Pipeline: Decouples hardcoded weights by utilizing a dedicated parsing script (parser.py) to convert raw ETF Excel exports into a clean, machine-readable JSON format.

Risk-Adjusted Scoring: Calculates momentum by dividing cumulative returns by annualized volatility, aggressively penalizing assets with high variance and rewarding smooth, consistent growth.

Multi-Horizon Composite Ranking: Evaluates performance across standard institutional lookback windows (1-Month, 3-Month, 6-Month, and YTD) to generate a blended composite score, filtering out transient noise.

Automated Visual Analytics: Programmatically generates publication-ready matplotlib exhibits, including a dynamic Risk/Return scatter space and a benchmark-relative cumulative growth chart.

🚀 Getting Started
Prerequisites
Python 3.x

Core libraries: yfinance, pandas, numpy, matplotlib, openpyxl (for Excel parsing)

Installation
Clone the repository:
```bash
git clone [https://github.com/GodsonIrabor/Equity-Momentum-Analyzer.git](https://github.com/GodsonIrabor/Equity-Momentum-Analyzer.git)
cd Equity-Momentum-Analyzer
```
Activate your virtual environment (if using one) and install dependencies:
```bash
pip install -r requirements.txt
```
Running the Engine
First, parse your raw ETF holdings file to generation the configuration matrix:
```bash
python parser.py
```
Execute the primary analytics engine to fetch live market data and spin up the visual dashboard:
```bash
python momentum.py
```
## 🧠 Methodology
The core logic of this engine rests on the principle that absolute returns are secondary to risk-adjusted performance. The momentum score is calculated as:

$$
Momentum = \frac{R_c}{\sigma_{ann}}
$$

Where $R_c$ is the cumulative return over the specified horizon, and $\sigma_{ann}$ is the annualized volatility of daily returns. By aggregating these scores across 21-day, 63-day, 126-day, and YTD windows, the composite rank identifies structural, persistent momentum rather than volatile, short-term spikes.

## 🖼 Visualizing the Space
The engine automatically generates two primary analytical views:
* **Risk vs Return Space:** A scatter plot mapping annualized risk against YTD returns, with marker size and color-mapping (Red-Yellow-Green) driven dynamically by the asset's underlying momentum score.
* **YTD Sector Analysis:** A time-series evaluation overlaying the sector benchmark's average performance against the top leading constituents and the bottom laggard.