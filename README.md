# 🌌 SCALE - Dashboard

Interactive dashboard for visualization and exploration of astronomical data.

## ✨ Overview

Scale Dashboard is a web application designed to facilitate the visualization of astronomical datasets through interactive plots and dashboards. The platform provides dedicated views for spectral analysis, abundance studies, BPT diagnostics, sky mapping, and statistical exploration.

## ✨ Data Availability
The datasets used during the development of this dashboard are not currently included in this repository.

Only the dashboard framework and visualization tools are provided. The original scientific data cannot be distributed at this time.

However, the application was designed to be flexible and can be adapted to any tabular dataset containing the required information for each analysis module. By modifying the data loading functions and mapping the appropriate columns, users can integrate their own datasets and generate the corresponding visualizations.

Expected data may include information such as:

- Object identifiers
- Celestial coordinates (RA/Dec)
- Stellar continuum model
- Emission-line measurements
- Chemical abundance estimates

Refer to the data loading utilities in `src/loaders.py` for customization and integration of new datasets.


## ✨ Features

- 🏠 Home page with project overview
- 🌌 Sky map visualization
- 📈 Spectral data analysis
- 📉 BPT diagnostic diagrams
- 🔬 Chemical abundance exploration
- 📊 Statistical analysis dashboard
- 🎨 Custom dashboard theme and styling
- ⚡ Interactive Plotly visualizations

## ✨ Project Structure

```
scale-dashboard/
├── assets/
│   └── css/
│       └── theme.css
├── data/
├── pages/
│   ├── abundance.py
│   ├── bpt.py
│   ├── home.py
│   ├── sky_map.py
│   ├── spectra.py
│   └── stats.py
├── src/
│   ├── __init__.py
│   ├── layout.py
│   ├── loaders.py
│   └── utils.py
├── app.py
└── README.md
```

## ✨ Installation

Clone the repository:

```
git clone https://github.com/your-username/scale-dashboard.git
cd scale-dashboard
```

Create and activate a virtual environment:

```
python -m venv .venv
```

Linux/macOS:

```
source .venv/bin/activate
```

Windows:

```
.venv\Scripts\activate
```

Install the dependencies:

```
pip install -r requirements.txt
```


## ✨ Running the Application

Start the dashboard with:

```
python app.py
```

Then open your browser and navigate to:

```
http://127.0.0.1:8050/
```

## ✨ Dashboard preview

![alt text](home_page.png)

## ✨ How to Use

After starting the application, navigate through the pages using the sidebar menu.

#### ⌂ Home
Provides an overview of the project and its objectives, along with navigation to the available analyses.

#### ◎ Sky Map
Visualizes the spatial distribution of astronomical objects across the sky.

#### ⌁ Spectra explorer
Allows inspection and analysis of spectral data through interactive plots.

#### ◈ BPT Diagram
Presents Baldwin-Phillips-Terlevich (BPT) diagnostic diagrams for galaxy classification based on emission-line ratios.

#### ◉ Abundance
Displays chemical abundance distributions and related visualizations for the selected dataset.

#### Σ Statistics
Provides descriptive statistics and summary visualizations of the loaded dataset.



## ✨ Contributing

Suggestions, improvements, and bug reports are welcome. Feel free to open an issue or submit a pull request.

## ✨ Author
Developed by Kelly F. Heckler

This project was created as part of a scientific research initiative focused on the visualization and exploration of astronomical data.

## Acknowledgements
This project was developed with support from the São Paulo Research Foundation (FAPESP).

The author gratefully acknowledges FAPESP for funding and supporting the research activities that contributed to the development of this dashboard and its associated scientific analyses.