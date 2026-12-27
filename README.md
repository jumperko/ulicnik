# Uličník

Prototyp hry na objavovanie ulíc Bratislavy podľa GPS telefónu: https://jumperko.github.io/ulicnik/

Zbieraš úseky: ulicu od križovatky po križovatku a každý chodník zvlášť. Príď tam, ťukni na úsek a zo sivého sa stane zelený. Každá ulica má tabuľu, ktorá sa plní podľa toho, koľko percent jej dĺžky máš.

- `index.html` je celá hra, nič sa nebuilduje. Potrebuje https, inak prehliadač nedá polohu.
- `data/` sú úseky Bratislavy z OpenStreetMap. Vyrába ich `tools/mapa.py`. Obnova mapy: Actions → Mapa Bratislavy → Run workflow.
- Limity (vzdialenosť od úseku, presnosť GPS) sú konštanty na začiatku skriptu.
- `?test=1` v adrese: polohu určíš ťuknutím do mapy, postup sa ukladá zvlášť.
- Začekované úseky sú uložené len v prehliadači telefónu.

Dáta: © prispievatelia [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL). Mapový podklad: [OpenFreeMap](https://openfreemap.org), © OpenMapTiles. Knižnica: MapLibre GL JS.
