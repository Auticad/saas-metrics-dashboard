# Guida alla skill: quick-chart

## Cosa fa

Legge il CSV del progetto e genera un grafico interattivo basato sulla richiesta dell'utente. Prima di costruire il grafico, consulta automaticamente il file `references/chart-style-guide.md` per applicare uno stile visivo coerente.

### Stile applicato automaticamente (da chart-style-guide.md)
- Tema: `plotly_dark` (sfondo scuro)
- Palette colori: viola/verde/giallo (`#6366f1`, `#8b5cf6`, `#a78bfa`, `#c4b5fd`, `#34d399`, `#fbbf24`)
- Font Arial 14px, griglia leggera al 30% di opacità
- Annotazione automatica dei valori min/max sui grafici a linee
- Esportazione doppia: **HTML interattivo** + **PNG statico**

### Workflow interno
1. Identifica metrica, raggruppamento e intervallo temporale dalla richiesta
2. Sceglie il tipo di grafico più adatto (linee, barre, heatmap, scatter, ecc.)
3. Scrive uno script Python con Plotly
4. Salva il file nella cartella `charts/`
5. Esegue lo script e conferma il percorso del file generato

## Quando si attiva

La skill si attiva automaticamente quando l'utente chiede un **grafico**, **plot**, **visualizzazione** o un **confronto** tra colonne del dataset.

## Prompt consigliati

**Prompt base:**
> Crea un grafico [tipo o "appropriato"] che mostri [metrica] per [raggruppamento o periodo temporale]. Salva l'output nella cartella charts/.

**Esempi concreti:**
> Crea un grafico a linee del `monthly_recurring_revenue` nel tempo, raggruppato per regione. Salva l'output nella cartella charts/.

> Fai un grafico che confronti `churn_rate` e `signups` per trimestre.

> Mostrami la distribuzione dei signup per regione con un grafico a barre.

> Crea una heatmap dell'utilizzo delle feature per mese.

## Nota operativa

La skill richiede che il file CSV sia presente nella cartella del progetto con un nome che inizia per `saas_metrics_`. Verifica anche che la cartella `charts/` esista o che Claude abbia i permessi per crearla. Se il file `references/chart-style-guide.md` viene modificato, lo stile dei grafici cambierà di conseguenza.
