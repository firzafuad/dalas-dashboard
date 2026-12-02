# Project Title

## Table of Contents

- [About](#about)
- [Getting Started](#getting_started)
- [Repository Structure](#structure)

## About <a name = "about"></a>

A dashboard showing how Ukraine's economy has shifted since the start of the Ukraine-Russia War in 2022

## Getting Started <a name = "getting_started"></a>

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

- **Python 3.8** or later

### Installing

**Clone the repository**
```bash
git clone https://github.com/firzafuad/dalas-dashboard.git
```
**Install Dependencies**
<br>You might need to create a virtual environment first
```bash
pip install -r requirements.txt
```
**Development**
```bash
python main.py
```
Visit: http://localhost:8050
> To disable debug mode, set the value of the debug parameter in main.py to False

## Repository Structure <a name = "structure"></a>
```bash
/dalas-dashboard
├── /assets
│   ├── dark.css            # Global and component styles
│   ├── merged_dataset.csv  # Main dataset
│   ├── oblasts.geojson     # Ukraine's oblasts border geodataset
│   └── tooltip.js          # Tooltip
│
├── /views
│   ├── macro.py            # View A: Macro Time-Series & War Milestones
│   ├── regional.py         # View B: Regional Oblast Distortion
│   ├── distribution.py     # View C: Commodity Distribution
│   └── correlation.py      # View D: Correlation Heatmap
│
├── callbacks.py            # Callback functions
├── components.py           # kpi(), dd(), buttons
├── data.py                 # Data loader (loads once), helper functions
├── main.py                 # Entry point: creates Dash(), runs server
├── requirements.txt        # Packages required to launch dashboard
├── theme.py                # Styles (soon will be removed)
└── README.md
