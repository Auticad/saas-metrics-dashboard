---
name: quick-chart
description: Genera un grafico rapido per una o due colonne del dataset CSV.
  Usare quando l'utente chiede un grafico, un plot, una visualizzazione o un confronto.
---
Leggi `saas_metrics_*.csv` e genera un grafico in base alla richiesta dell'utente.

Prima di costruire il grafico, consulta `references/chart-style-guide.md` per le regole di stile.

Includi:
1. **Tipo di grafico** - appropriato per i dati (istogramma, barre, linee, scatter, ecc.)
2. **Etichette degli assi e titolo**
3. **Legenda** (se si confrontano più colonne)
4. **Breve interpretazione** - cosa mostra il grafico

## Workflow
1. Analizza la richiesta dell'utente per identificare: metrica, raggruppamento, intervallo temporale
2. Scegli il tipo di grafico più adatto (linee, barre, heatmap, scatter, ecc.)
3. Scrivi uno script Python usando Plotly
4. Salva nella cartella `charts/` come HTML interattivo
5. Esegui lo script e conferma il percorso del file di output

Concludi sempre con: "💡 Passo successivo suggerito:" e raccomanda un'analisi di follow-up.
