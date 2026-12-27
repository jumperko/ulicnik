# Uličník

Prototyp hry na objavovanie ulíc podľa GPS telefónu. Zbieraš úseky: ulicu od križovatky po križovatku a každý chodník zvlášť. Príď tam, ťukni na úsek a zo sivého sa stane zelený.

- Celá hra je v `index.html`, nič sa nebuilduje. Potrebuje https, inak prehliadač nedá polohu.
- Každá ulica má tabuľu, ktorá sa plní podľa toho, koľko percent jej dĺžky máš.
- Limity (vzdialenosť od ulice, presnosť GPS) sú konštanty na začiatku skriptu.
- `?test=1` v adrese: polohu určíš ťuknutím do mapy, postup sa ukladá zvlášť.
- Začekované úseky sú uložené len v prehliadači telefónu.

Mapa a názvy ulíc: © prispievatelia [OpenStreetMap](https://www.openstreetmap.org/copyright), ulice cez Overpass API. Mapová knižnica: Leaflet.
