# SaaS Metrics Dashboard — 2025

> **In breve (EN):** a small Python/Pandas pipeline that turns a monthly SaaS metrics CSV (Jan–Jun 2025, 3 plans × 3 regions) into five charts and a static HTML dashboard. Data are fictitious. [Live demo](https://auticad.github.io/saas-metrics-dashboard/).

Pipeline di analisi e visualizzazione di metriche SaaS: legge un CSV mensile, calcola MRR, nuove registrazioni, churn e utilizzo delle funzionalità, produce cinque grafici PNG e li presenta in una dashboard HTML statica.

**Demo:** <https://auticad.github.io/saas-metrics-dashboard/>

## Dati

- `data/saas_metrics_2025.csv`: 54 righe = 6 mesi (gennaio–giugno 2025) × 3 piani (Free, Silver, Gold) × 3 regioni (Europe, North America, Asia Pacific).
- **I dati sono fittizi**: non provengono da alcuna azienda reale. Il CSV è statico: nel repository non c'è un generatore, quindi non esiste un seme da riprodurre.
- Colonne: `month`, `date`, `plan`, `new_signups`, `churned_users`, `active_users`, `mrr_eur`, `support_tickets`, `avg_response_time_min`, `nps_score`, `feature_usage_ai_chat`, `feature_usage_voice`, `feature_usage_translation`, `conversion_free_to_paid`, `region`.

## Come sono calcolate le metriche

| Grafico | Calcolo (come in `dashboard.py`) |
|---|---|
| MRR | somma di `mrr_eur` per mese e piano (le tre regioni sommate) |
| Nuove registrazioni | somma di `new_signups` per mese e regione |
| Churn | per ogni riga `churned_users / active_users`; poi **media semplice** per piano e regione (non ponderata sugli utenti attivi) |
| Utilizzo funzionalità | somma mensile delle tre colonne `feature_usage_*`, mostrata come heatmap |

La media non ponderata del churn è una scelta semplice, non l'unica possibile: con pochi utenti attivi in una riga, il suo tasso pesa quanto quello di una riga molto più grande.

## Struttura

```
index.html                  dashboard statica (pubblicata con GitHub Pages)
dashboard.py                legge il CSV e genera i grafici in docs/charts/
data/saas_metrics_2025.csv  dataset fittizio
docs/charts/                i cinque PNG generati
docs/                       PLAN.md, PLAN_EXCEL.md e il report PDF del primo semestre
tools/                      generate_excel.py, generate_report_pdf.py
output/                     report PDF per regione/trimestre e cartella Excel generati dagli script
requirements.txt
```

## Avvio in locale

```bash
git clone https://github.com/Auticad/saas-metrics-dashboard.git
cd saas-metrics-dashboard
pip install -r requirements.txt

python dashboard.py                  # rigenera i grafici in docs/charts/
python -m http.server 8080           # poi apri http://localhost:8080
```

## Stack

Python 3.11 · Pandas · Matplotlib · Seaborn · HTML/CSS statico · GitHub Pages.

## Contatti

Pietro Cammise — [pietro_cam@hotmail.com](mailto:pietro_cam@hotmail.com) · [GitHub](https://github.com/Auticad) · [CV](https://auticad.github.io/cv_cammise)

## Licenza

MIT: vedi [LICENSE](LICENSE).
