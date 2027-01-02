# Arkistorepositorio

Arkisto (`mikknikk/aiheseurain-archive`) säilyttää käsitellyt toimitukset, epäonnistuneet toimitusyritykset ja niiden metatiedot.

## Hakemistorakenne

Onnistunut toimitus tallennetaan käsittelyhetken Helsinki-aikavyöhykkeen mukaiseen vuosikuukauteen:

```text
/YYYY/MM/<task_id>/
```

Epäonnistuneet yritykset säilytetään erillisinä hakemistoina, joiden nimessä on alkuperäinen `task_id` ja epäonnistumishetken tunniste. Uudelleenyritys voi siten säilyttää saman tehtävätunnisteen ylikirjoittamatta aiempaa epäonnistumismerkintää.

## Toimituskansion sisältö

Tavallisia tiedostoja ovat:
- `.task.json`: tehtävän tilannekuva.
- `metadata.json`: raportintuottajan tehtävämetatiedot.
- `item.xml`: julkaistava RSS-item, jos tehtävä tuotti raportin.
- `no-report`: normaali onnistunut tulos, jossa raporttia ei tuotettu.
- `.publication.json`: vastaanottajan luomat julkaisutiedot, kuten vakaa GUID, monitor-tunniste ja julkaisuaika.
- `task-completed`: vastaanottajan merkintä onnistuneesta käsittelystä.
- `task-failed` ja tarvittaessa `.failure.json`: epäonnistuneen yrityksen auditointitiedot.
- Tehtävätyyppikohtaiset tilannekuvat, kuten `events.json`, `screenings.json` tai `tv-broadcasts.json`.

Arkistopolkujen muodostaminen ja toimitusten etsiminen on keskitetty Aiheseurain-repositorion `scripts/archive.py)-moduuliin.

## Viimeisimmät toimitukset monitoreittain

Arkiston juuressa oleva `latest-deliveries.json` on automaattisesti muodostettava indeksi. `.github/workflows/update-latest-deliveries.yml` rakentaa sen arkistomerkintöjen perusteella. Indeksi sisältää jokaiselle monitorille viimeisimmän onnistuneesti valmistuneen toimituksen:
- `monitor_id`: pysyvä seurannan tunniste.
- `task_id` ja `archive_path`: tehtävän yksilöinti ja arkistosijainti.
- `completed_at`: valmistumishetki; ensisijainen lähde on `task-completed)-merkinnän Git-commit-aika.
- `state_files`: toimituksen mukana tulleiden rekisteri- ja tilannekuvatiedostojen polut.

Indeksin koostaja huomioi vain `task-completed)-merkinnällä varustetut toimitukset. Onnistuneet `no-report)-ajot sisältyvät, jos niillä on vaaditut tilannekuvat. Epäonnistuneita tai keskeneräisiä yrityksiä ei nosteta uusimmaksi.

## Tehtävätilannekuvat

Raportintuottajan käyttämät juuritason `current-task.json`- ja `completed-tasks.json`-tilannekuvat eivät kuulu Arkistoon. Ne julkaistaan Inboxin juuressa. Arkisto sisältää toimituskohtaiset `.task.json)-tilannekuvat.

## Muut repositoriot

- Aiheseurain: [mikknikk/aiheseurain](https://github.com/mikknikk/aiheseurain).
- Inbox: [mikknikk/aiheseurain-inbox](https://github.com/mikknikk/aiheseurain-inbox).
- Julkaisut: [mikknikk/aiheseurain-publications](https://github.com/mikknikk/aiheseurain-publications).
