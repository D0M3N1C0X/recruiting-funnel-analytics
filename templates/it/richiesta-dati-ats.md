# Richiesta di dati all'ATS

**A:** [amministratore ATS / referente del fornitore]
**Da:** [nome, ruolo]
**Data:** [data]
**Oggetto:** Estrazione delle candidature per la revisione trimestrale della selezione, [trimestre]

Ogni trimestre verifichiamo i tassi di selezione per fase, per controllare che ogni passaggio del processo di
assunzione tratti in modo coerente i diversi gruppi di candidati. Vi chiediamo un'estrazione delle candidature con le
colonne seguenti, per le posizioni aperte tra il **[data inizio]** e il **[data fine]**, in CSV o Excel.

## Colonne

| Colonna | Contenuto | Necessaria |
|---|---|---|
| `application_id` | Identificativo della candidatura nell'ATS, pseudonimo | Sì |
| `requisition_id` | La posizione a cui si riferisce | Sì |
| `applied_date` | Data della candidatura | Sì |
| `furthest_stage` | La fase più avanzata raggiunta (vedi la tabella di corrispondenza) | Sì |
| `outcome` | Esito in quella fase: scartato, ritirato, non selezionato, offerta rifiutata, assunto, ancora aperto | Sì |
| `source` | Canale di provenienza | Sì |
| `department`, `level` | Della posizione | Sì |
| `gender` | Come dichiarato, compreso "non dichiarato" | Se raccolto |
| `age_band` | Under 30, 30-49, 50+ (non la data di nascita) | Se raccolta |
| `career_break` | Se il CV presenta un'interruzione di almeno 12 mesi, se l'ATS lo registra | Se registrato |

## Cosa **non** serve

Nomi, email, telefoni, CV, lettere di presentazione, note dei colloqui, commenti liberi. Vi preghiamo di escluderli
dall'estrazione.

## Corrispondenza delle fasi

Indicate ogni stato usato dal sistema e la fase a cui appartiene. Li ricondurremo a: Candidatura, Screening CV,
Colloquio telefonico, Colloquio, Offerta, Assunzione. Segnalate in particolare gli stati "in attesa" o "trasferito ad
altra posizione".

| Stato ATS | Nostra fase | Significato (ritirato dal candidato / scartato da noi / altro) |
|---|---|---|
| [stato] | [fase] | [significato] |

## Passaggi automatizzati

Se una fase usa punteggi, classifiche o filtri automatici, indicate quale fase, quale strumento e versione, e se una
persona riesamina ogni scarto automatico.

## Trattamento

L'estrazione sarà conservata in [luogo], con accesso limitato a [ruoli], usata solo per questa revisione e cancellata
dopo [periodo, coerente con il registro dei trattamenti]. Base giuridica e conservazione sono quelle indicate nel
registro dei trattamenti per l'analisi della selezione, riferimento [rif].
