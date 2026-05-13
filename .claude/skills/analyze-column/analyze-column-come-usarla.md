# Guida alla skill: analyze-column

## Cosa fa

Legge automaticamente il file CSV del progetto (nome che inizia con `saas_metrics_*.csv`) e produce un'analisi statistica completa di una colonna specifica indicata dall'utente.

### Output generato
- Tipo di dato e numero di valori unici
- Statistiche descrittive: min, max, media, mediana, deviazione standard
- Forma della distribuzione (normale, asimmetrica, bimodale)
- Segnalazione di outlier o anomalie
- Istogramma testuale ASCII a 10 classi (per colonne numeriche)
- Interpretazione di business: cosa dice quella colonna sul business
- Suggerimento di analisi successiva

## Quando si attiva

La skill si attiva automaticamente quando l'utente usa parole chiave come **"analizza"**, **"descrivi"** o **"profila"** riferite a una colonna del dataset.

## Prompt consigliati

**Prompt base:**
> Analizza la colonna `[nome_colonna]` del dataset CSV. Fornisci statistiche descrittive complete, forma della distribuzione, eventuali outlier, un istogramma ASCII e un'interpretazione di business. Concludi con un suggerimento di passo successivo.

**Esempi concreti:**
> Analizza la colonna `monthly_recurring_revenue` del dataset. Voglio vedere la distribuzione, gli outlier e cosa mi dice sul business.

> Profila la colonna `churn_rate`: statistiche, anomalie e interpretazione.

> Descrivi la colonna `signups_by_region` con istogramma e commento di business.

## Nota operativa

La skill richiede che il file CSV sia presente nella cartella del progetto con un nome che inizia per `saas_metrics_`. Se il file è assente o ha un nome diverso, la skill non troverà i dati e fallirà.
