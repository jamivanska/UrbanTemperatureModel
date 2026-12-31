# UrbanTemperatureModel

Projektin tavoitteena on tutkia halutun asuinalueen lämpösaarekeilmiötä kasvillisuutta ja vesistöjä yhdistämällä. Lähteinä käytetään Sentinel-2- ja Landsat-satelliittien dataa.
Analyysi on toteutettu Pythonilla raakakanavien ja Microsoft Planetary Computerin STAC API -rajapinnan avulla.

## Projektin nykytila:

- [x] Sentinel-2 raakakanavien (`B03`, `B04`, `B08`) luku ja mallidata (`data/raw/`)
- [x] `NDVI`-indeksin laskenta ja perusvisualisointi
- [x] Microsoft Planetary Computer STAC API -integraatio
- [x] Päivämäärä- ja pilvisyysvertailu Sentinel-2- ja Landsat-kuvien välillä
- [x] Landsat `lwir11` (`ST_B10`) pintalämpötiladatan haku, skaalaus celsiusasteisiin (°C) ja yhteensovitus (`reproject`) Sentinel-2-ruudukkoon
- [ ] Sentinel-2-kanavien (`B03`, `B04`, `B08`) haku API:n kautta saman päivän vertailuun
- [ ] Käyttöliittymän luonti
- [ ] `NDWI`-indeksin laskenta
- [ ] Varsinainen datatiedeanalyysi (korrelaatiot, hajontakuviot ja mallinnus)

## Datalähteet ja lisenssit

Tässä projektissa hyödynnetään avointa satelliittidataa ja julkisia rajapintoja:
- Sentinel-2 (kasvillisuus ja vesi): Contains modified Copernicus Sentinel data [2026].
- Landsat 8/9 (pintalämpötila): Landsat data courtesy of the U.S. Geological Survey.
- Rajapinta ja datan jakelu: datan haku tapahtuu Microsoft Planetary Computer STAC API -rajapinnan kautta.