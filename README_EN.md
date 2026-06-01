# In-Hospital DRG Grouping Anomaly Detector

## Project Overview

This tool detects systemic deviations in in-hospital DRG grouping and standard weights, helping the medical insurance office quickly identify anomalous cases and generate audit logs for review.

## Core Features

- **Data Simulation Layer**: Generates mock inpatient case data based on in-hospital preference baselines
- **Preference Modeling Engine**: Builds in-hospital actual grouping distribution models for each DRG category
- **Anomaly Detection Layer**: Detects anomalous cases using multi-level threshold rules and IQR statistical methods
- **Attribution Explanation Generator**: Generates Chinese attribution explanations for anomalous cases (rule engine, optional LLM polishing)
- **Report Generation**: Supports audit tables, CSV, and Excel multi-format export

## Tech Stack

- Python 3.10+
- pandas, pyyaml, rich, openpyxl
- scikit-learn (optional IsolationForest)
- FastAPI (optional API layer)

## Directory Structure

```
drg-anomaly-detector/
├── README.md
├── buymeacoffee.png
├── .gitignore
├── requirements.txt
├── config.yaml.example
├── data/
│   ├── standard_rw.yaml       # CHS-DRG standard weight reference
│   ├── departments.json       # Department code mapping
│   ├── hospital_baseline.json # In-hospital preference baseline
│   └── mock_cases.jsonl       # Mock case data
├── src/
│   ├── data_generator.py     # Data generator
│   ├── preference_model.py    # Preference modeling engine
│   ├── anomaly_detector.py    # Anomaly detection engine
│   ├── explanation_generator.py # Attribution explanation
│   ├── report_formatter.py    # Report formatter
│   ├── config_loader.py       # Config loader
│   ├── storage.py             # Data persistence
│   ├── logger.py              # Logging module
│   ├── visualizer.py          # Visualization module
│   └── main.py                # CLI main entry
└── tests/
    ├── test_data_generator.py
    ├── test_preference_model.py
    └── test_anomaly_detector.py
```

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Generate Mock Data

```bash
python src/main.py --generate-data
```

### Run Anomaly Detection

```bash
python src/main.py --run-check
python src/main.py --run-check --threshold 0.20 --output-format table
python src/main.py --run-check --output-format csv --output results.csv
```

### View Help

```bash
python src/main.py --help
```

## Configuration

Edit `config.yaml.example` and rename to `config.yaml`:

```yaml
threshold_mild: 0.10      # Mild anomaly threshold
threshold_moderate: 0.20   # Moderate anomaly threshold
threshold_severe: 0.35     # Severe anomaly threshold
output_format: table       # Output format: table/csv/json
llm_enabled: false        # Enable LLM attribution (off by default)
llm_api_key: ""            # LLM API Key
```

## DRG Anomaly Detection Logic

| Deviation Direction | Deviation Magnitude | Possible Cause | Recommended Action |
|---------|---------|---------|---------|
| High | > 15% | Possible upcoding | Focus on main diagnosis and procedures |
| Low | > -10% | Possible low-coding with high reimbursement | Check for code downgrading |

## Output Example

```
============== DRG Grouping Anomaly Detection Report ==============
Total Cases: 500 | Anomalous: 75 (15.0%)
----------------------------------------
Anomaly Level Distribution:
  Mild (10-20%): 30 (6.0%)
  Moderate (20-35%): 30 (6.0%)
  Severe (>35%):   15 (3.0%)
----------------------------------------
Anomaly Type Distribution:
  Upcoding (High): 45 (60.0%)
  Low-coding (Low): 30 (40.0%)
----------------------------------------
Top 3 Departments by Anomaly Rate:
  Cardiology: 22.5%
  Orthopedics: 18.0%
  Pulmonology: 15.0%
```