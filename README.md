# aiheseurain-archive

Aiheseuraimen käsiteltyjen toimitusten arkisto.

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

Arkistopolkujen muodostaminen ja toimitusten etsiminen on keskitetty Aiheseuraimen `scripts/archive.py`-moduuliin. Muut skriptit käyttävät samaa logiikkaa. Myös myöhemmin kehitettävän Valvomon arkistohakujen tulee perustua tähän yhteiseen arkistorajapintaan.

## Raportintuottajan tehtävätilan peilit

Arkiston juuressa ylläpidetään kahta tehtäväkierron tilannekuvaa:

- `current-task.json`: aktiivinen tehtäväpyyntö.
- `completed-tasks.json`: valmistuneiden tehtävien historia.

Ydinrepositorion tehtäväkierron workflow päivittää nämä tiedostot aina, kun se tallentaa uuden tehtävätilan. Raportintuottajan tulee lukea molemmat tiedostot samasta arkistorepositorion commitista. Alkuperäiset kirjoituslähteet ovat edelleen ydinrepositorion `tasks/`-hakemistossa; arkiston juuritason tiedostot ovat raportintuottajan lukukopiot.
