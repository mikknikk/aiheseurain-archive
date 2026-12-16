# Arkistorepositorio

Arkistorepositorio (`mikknikk/aiheseurain-archive`) sisältää Aiheseurain-järjestelmän käsitellyt toimitukset ja niiden arkistometatiedot.

## Hakemistorakenne

Jokainen toimitus tallennetaan valmistumisajankohdan mukaisesti:

```text
/YYYY/MM/<task_id>/
```

Vuosi ja kuukausi määräytyvät toimituksen käsittelyhetken Helsinki-aikavyöhykkeen mukaan. Toimituksen yksilöivä tunniste on aina `task_id`, ei hakemistopolku.

## Toimituskansion sisältö

Toimituskansion sisäinen rakenne säilyy tehtävätyypin mukaisena. Tavallisia tiedostoja ovat esimerkiksi:

- `metadata.json`: tuottajan toimittamat tehtävän metatiedot.
- `item.xml`: julkaistava RSS-item, jos tehtävä tuotti raportin.
- `no-report`: merkintä siitä, ettei raporttia tuotettu.
- `.publication.json`: vastaanottajan luomat julkaisutiedot, kuten vakaa GUID ja julkaisuaika.
- `task-completed`: merkintä siitä, että julkaisu ja arkistointi ovat valmistuneet.

Arkistopolkujen muodostaminen ja toimitusten etsiminen on keskitetty Aiheseurain-repositorion `scripts/archive.py`-moduuliin. Muut skriptit käyttävät samaa logiikkaa. Myös myöhemmin kehitettävän Valvomon arkistohakujen tulee perustua tähän yhteiseen arkistorajapintaan.

## Tehtävätilannekuvat

Raportintuottajan käyttämät `current-task.json`- ja `completed-tasks.json`-tilannekuvat eivät kuulu Arkistorepositorioon. Ne julkaistaan Aiheseurain-repositorion tehtäväkierron yhteydessä Inbox-repositorion juureen. Arkistorepositorio sisältää vain käsitellyt toimitukset ja niiden arkistotiedot.

## Järjestelmän muut repositoriot

- Aiheseurain-repositorio: `mikknikk/aiheseurain`.
- Inbox-repositorio: `mikknikk/aiheseurain-inbox`.
- Julkaisurepositorio: `mikknikk/aiheseurain-publications`.
