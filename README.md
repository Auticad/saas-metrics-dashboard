# SaaS Metrics Dashboard — 2025

<p align="center">
  <strong>Pipeline di analisi e visualizzazione metriche SaaS · Jan–Jun 2025</strong><br/>
  Python · Pandas · Matplotlib · Seaborn · HTML dark-theme<br/><br/>
  <a href="https://auticad.github.io/saas-metrics-dashboard">Live demo · GitHub Pages</a>
</p>

---

## Panoramica

Dashboard di analisi metriche per un prodotto SaaS su dataset sintetico gen–giu 2025. Lo script Python genera 4 grafici ad alta risoluzione (MRR, signup, churn, feature usage) esportati come PNG e integrati in una dashboard HTML con tema dark. Il progetto copre l'intero ciclo: ingestione dati CSV → aggregazioni Pandas → visualizzazioni matplotlib/seaborn → pubblicazione statica su GitHub Pages.

---

## Stack tecnico

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-f7c948?style=for-the-badge&logo=python&logoColor=1a1a1a" alt="Python"/>
  <img src="https://img.shields.io/badge/Pandas-data-4a6cf7?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas"/>
  <img src="https://img.shields.io/badge/Matplotlib-charts-f7c948?style=for-the-badge&logo=python&logoColor=1a1a1a" alt="Matplotlib"/>
  <img src="https://img.shields.io/badge/Seaborn-heatmap-4a6cf7?style=for-the-badge&logo=python&logoColor=white" alt="Seaborn"/>
</p>
<p align="center">
  <img src="https://img.shields.io/badge/HTML5-dark_theme-f7c948?style=flat-square&logo=html5&logoColor=1a1a1a" alt="HTML5"/>
  <img src="https://img.shields.io/badge/GitHub_Pages-deploy-4a6cf7?style=flat-square&logo=github&logoColor=white" alt="GitHub Pages"/>
</p>

---

## Struttura del repository

```
saas-metrics-dashboard/
├── data/
│   └── saas_metrics_2025.csv        # Dataset sintetico Jan–Jun 2025
├── docs/
│   ├── index.html                   # Dashboard HTML dark-theme
│   └── charts/                      # Output PNG generati da dashboard.py
│       ├── 00_dashboard_overview.png
│       ├── 01_mrr_trend.png
│       ├── 02_signups_by_region.png
│       ├── 03_churn_rate.png
│       └── 04_feature_heatmap.png
├── dashboard.py                     # Script principale di generazione grafici
├── requirements.txt
└── README.md
```

---

## Metriche analizzate

| Chart | Metrica | Dimensioni |
|---|---|---|
| MRR Trend | Monthly Recurring Revenue | Piano (Free · Silver · Gold) |
| Signups | Nuove registrazioni mensili | Regione (Europe · North America · Asia Pacific) |
| Churn Rate | Tasso di abbandono medio | Piano × Regione — grouped bar con media dataset |
| Feature Usage | Utilizzo funzionalità (row-normalized) | AI Chat · Voice · Translation |

---

## Come avviare in locale

```bash
git clone https://github.com/Auticad/saas-metrics-dashboard.git
cd saas-metrics-dashboard

# Installa le dipendenze
pip install -r requirements.txt

# Genera i grafici → docs/charts/
python dashboard.py

# Visualizza la dashboard nel browser
python -m http.server 8080 --directory docs
# Vai su http://localhost:8080
```

---

## Output

Lo script `dashboard.py` produce 5 file PNG in `docs/charts/`:

| File | Contenuto |
|---|---|
| `00_dashboard_overview.png` | Pannello 2×2 con tutti i grafici — DPI 300 |
| `01_mrr_trend.png` | MRR mensile per piano con area shading |
| `02_signups_by_region.png` | Nuovi signup per regione con annotazione crescita APAC |
| `03_churn_rate.png` | Churn medio per piano e regione con linea media dataset |
| `04_feature_heatmap.png` | Heatmap utilizzo funzionalità normalizzata per riga |

---

## Progetti correlati

| Progetto | Descrizione | Link |
|---|---|---|
| `cv_cammise` | CV interattivo pubblicato su GitHub Pages | [auticad.github.io/cv_cammise](https://auticad.github.io/cv_cammise) |
| `portfolio-cammise` | Portfolio 2D/3D — slideshow con 23 tavole | [auticad.github.io/portfolio-cammise](https://auticad.github.io/portfolio-cammise) |
| `python-data-lab` | Esercizi pratici su Python, T-SQL e Jupyter | [github.com/Auticad/python-data-lab](https://github.com/Auticad/python-data-lab) |

---

## Contatti

<p align="center">
  <a href="mailto:pietro_cam@hotmail.com">pietro_cam@hotmail.com</a>
  &nbsp;·&nbsp;
  <a href="https://auticad.github.io/portfolio-cammise">Portfolio 2D/3D</a>
</p>
