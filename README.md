# Uličník

Prototyp hry na objavovanie ulíc podľa GPS telefónu. Príď na ulicu, kde si ešte nebol, ťukni na ňu a zo sivej sa stane zelená.

- Celá hra je v `index.html`, nič sa nebuilduje. Potrebuje https, inak prehliadač nedá polohu.
- Limity (vzdialenosť od ulice, presnosť GPS) sú konštanty na začiatku skriptu.
- `?test=1` v adrese: polohu určíš ťuknutím do mapy, postup sa ukladá zvlášť.
- Začekované ulice sú uložené len v prehliadači telefónu.

Mapa a názvy ulíc: © prispievatelia [OpenStreetMap](https://www.openstreetmap.org/copyright), ulice cez Overpass API. Mapová knižnica: Leaflet.
