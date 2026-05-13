---
name: analyze-column
description: Analizza una colonna specifica del dataset CSV. Usare quando l'utente chiede
  statistiche, distribuzione, outlier o qualità dei dati di una colonna.
  Usare anche quando l'utente dice "analizza", "descrivi" o "profila" una colonna.
---
Leggi `saas_metrics_*.csv` e fornisci un'analisi statistica completa della
colonna indicata dall'utente.

Includi:
1. **Tipo di dato e numero di valori unici**
2. **Min, max, media, mediana, deviazione standard** (se numerica)
3. **Forma della distribuzione** - è normale, asimmetrica, bimodale?
4. **Outlier o anomalie** - segnala qualsiasi valore insolito
5. **Istogramma ASCII** (se numerica, 10 classi)
6. **Interpretazione di business** - cosa ci dice questa colonna sul business?

Concludi sempre con: "💡 Passo successivo suggerito:" e raccomanda un'analisi di follow-up.
