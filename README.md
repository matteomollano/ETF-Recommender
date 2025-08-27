# ETF Recommender

A data science project that recommends Exchange-Traded Funds (ETFs) by analyzing their underlying holdings data. The project collects, processes, and analyzes ETF data from various providers to generate tailored ETF recommendations.

## Features

- Aggregates ETF holdings data from major providers (iShares, Invesco, SSGA)
- Cleans and stores ETF data in a remote MongoDB database
- Provides utilities for data extraction, transformation, and loading (ETL)
- Generates ETF recommendations using Jaccard and Cosine similarity analysis
- Visualizes the top 10 recommended ETFs with graphs using matplotlib and seaborn

## Project Structure

```
.
├── recommender.py                # Main script for running the recommender
├── requirements.txt              # Python dependencies
├── etl/                          # ETL scripts for different providers
│   ├── database.py
│   ├── etf_master.py
│   ├── invesco.py
│   ├── ishares.py
│   ├── ssga.py
│   └── ssga/                     # SSGA ETF holdings Excel files
├── json/                         # Preprocessed ETF data in JSON format
│   ├── etf_master.json
│   ├── invesco_holdings.json
│   ├── ishares_holdings.json
│   └── ssga_holdings.json
├── utils/                        # Utility scripts
│   ├── chromedriver.py
│   ├── recommender_utils.py
│   └── user_agent.py
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

1. Clone the repository:
    ```zsh
    git clone https://github.com/matteomollano/ETF-Recommender.git
    cd ETF-Recommender
    ```

2. Create a virtual environment and activate:
    ```zsh
    python -m venv .venv
    source .venv/bin/activate
    ```

3. Install dependencies:
    ```zsh
    pip install -r requirements.txt
    ```

### Usage

Run the main recommender script:

```zsh
python recommender.py
```

## Data Sources

- ETF Master collection from StockAnalysis
- ETF Holdings collection from iShares, Invesco, and SSGA (State Street Global Advisors)

---

*This project is for educational and research purposes only. Not financial advice.*