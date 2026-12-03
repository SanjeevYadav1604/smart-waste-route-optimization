# Solid Waste Collection Route Optimization

A student prototype for **Solid Waste Collection Route Optimization Using Vehicle Routing Heuristics and Fill-Level Sensing**.

## Features
- Simulated smart-bin fill-level readings
- Configurable collection threshold
- Nearest-neighbour route construction
- 2-opt route improvement
- Vehicle stop-capacity limit
- Interactive map and estimated route distance

## Run in VS Code (Windows)

1. Install Python 3.10 or newer.
2. Open this project folder in VS Code.
3. Open Terminal → New Terminal.
4. (Optional but recommended) Create a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
5. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
6. Start the application:
   ```powershell
   python -m streamlit run app.py
   ```
7. Streamlit will show a local URL, usually `http://localhost:8501`. Open it in your browser.

## Project structure

```text
solid_waste_route_optimization/
├── app.py
├── requirements.txt
├── README.md
└── src/
    ├── __init__.py
    ├── data.py
    └── optimizer.py
```

## Important limitation
The bin coordinates and sensor readings are synthetic. The distance calculation uses straight-line geographic distance, not real road distance. A production version would need real sensor data and a road-network routing engine.
