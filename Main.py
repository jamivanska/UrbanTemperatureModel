import rasterio
from rasterio.warp import reproject, Resampling
import numpy as np
# import pandas as pd
import matplotlib.pyplot as plt
# import requests as rq
import pystac_client
import planetary_computer

polut : dict[str, str] = {
    "B03": "data/raw/B03_jkl_22062026.tiff",
    "B04": "data/raw/B04_jkl_22062026.tiff",
    "B08": "data/raw/B08_jkl_22062026.tiff"
}

kanavat = {}

for nimi, polku in polut.items():
    with rasterio.open(polku) as src:
        kanavat[nimi] = src.read(1)

    print(f"Tiedot kanavalle {nimi}: ")
    print("(rivit, sarakkeet): ", src.shape)
    print("kanavien lkm: ", src.count)
    print("koordinaatisto: ", src.crs)
    print("puuttuvaa dataa: ", src.nodata, "\n")

ndvi = (kanavat["B08"] - kanavat["B04"]) / (kanavat["B08"] + kanavat["B04"])

ndvi_min = np.nanmin(ndvi)
ndvi_max = np.nanmax(ndvi)
ndvi_keskiarvo = np.nanmean(ndvi)
ndvi_mediaani = np.nanmedian(ndvi)

ndvi_tunnusluvut = {
    "min": ndvi_min,
    "max": ndvi_max,
    "keskiarvo": ndvi_keskiarvo,
    "mediaani": ndvi_mediaani
}

for tunnusluku, arvo in ndvi_tunnusluvut.items():
    print(tunnusluku, ": ", arvo)


katalogi = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace
)

with rasterio.open(polut["B03"]) as ref:
    ref_coords = ref.crs
    ref_transform = ref.transform
    ref_shape = ref.shape
    ref_bounds = ref.bounds

kuvarajat = [ref_bounds.left, ref_bounds.bottom, ref_bounds.right, ref_bounds.top]
pvm_hakuvali = "2026-06-01/2026-07-30"
hakuehdot = {"eo:cloud_cover": {"lt": 50}}

haku_landsat = katalogi.search(
    collections = ["landsat-c2-l2"],
    bbox = kuvarajat,
    datetime = pvm_hakuvali,
    query = hakuehdot
)

landsat_kuvat = list(haku_landsat.items())
print(f"löytyi {len(landsat_kuvat)} Landsatilla otettua kuvaa.")

haku_sentinel2 = katalogi.search(
    collections = ["sentinel-2-l2a"],
    bbox = kuvarajat,
    datetime = pvm_hakuvali,
    query = hakuehdot
)

sentinel_kuvat = list(haku_sentinel2.items())
print(f"löytyi {len(sentinel_kuvat)} Sentinel-2:lla otettua kuvaa.")

if (len(landsat_kuvat) > 0):
    print(landsat_kuvat[0].properties["datetime"][:10])

yhteiset_parit : tuple[str, str, str ] = []
for ls in landsat_kuvat:
    ls_pvm : str = ls.properties["datetime"][:10]
    for s2 in sentinel_kuvat:
        s2_pvm : str = s2.properties["datetime"][:10]

        if (ls_pvm == s2_pvm):
            yhteiset_parit.append((ls_pvm, ls, s2))


print(f"yhteisiä päiviä löytyi {len(yhteiset_parit)} kappaletta.")

# järjestetään pienimmän pilvisyyden mukaan:
yhteiset_parit.sort(key = lambda pari: pari[1].properties["eo:cloud_cover"]
                    + pari[2].properties["eo:cloud_cover"])

pvm, ls_kuva, s2_kuva = yhteiset_parit[0]
print(f"Valitun kuvan pvm: {pvm}")
print(f"Landsatin kuvan pilvisyys: {ls_kuva.properties["eo:cloud_cover"]:.1f} %")
print(f"Sentinel-2:n kuvan pilvisyys: {s2_kuva.properties["eo:cloud_cover"]:.1f} %")

landsat_href = ls_kuva.assets["lwir11"].href
landsat_aligned = np.empty(ref_shape, dtype = np.float32)

with rasterio.open(landsat_href) as src:
    reproject(
        source = rasterio.band(src, 1),
        destination = landsat_aligned,
        src_transform = src.transform,
        src_crs = src.crs,
        dst_transform = ref_transform,
        dst_crs = ref_coords,
        resampling = Resampling.bilinear,
        dst_nodata = np.nan
    )

# Lämpötilan skaalaus Celsius-asteiksi:
landsat_celsius = (landsat_aligned * 0.00341802 + 149.0) - 273.15

print("minimilämpötila (°C): ", np.nanmin(landsat_celsius))
print("maksimilämpötila (°C): ", np.nanmax(landsat_celsius))
print("Lämpötilan keskiarvo (°C): ", np.nanmean(landsat_celsius))



figure, axes = plt.subplots(1, 2, figsize = (14, 6))

ndvi_kartta = axes[0].imshow(ndvi, cmap = "viridis", vmin = -0.5, vmax = 0.9)
axes[0].set_title("NDVI - kasvillisuus")
figure.colorbar(ndvi_kartta, ax = axes[0], label = "NDVI")

lampokartta = axes[1].imshow(landsat_celsius, cmap = "inferno", vmin = 18, vmax = 46)
axes[1].set_title("lämpötila - 17.7.2026")
figure.colorbar(lampokartta, ax = axes[1], label = "°C")

plt.tight_layout()
plt.show()

print("Ohjelma suoritettu onnistueneesi loppuun")