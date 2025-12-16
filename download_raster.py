from owslib.wcs import WebCoverageService
from requests import get
from shapely import wkb
from pathlib import Path
import csv
import time
import logging

logs_dir = Path(__file__).parent.parent / 'outputs' / 'logs' 
logs_dir.mkdir(exist_ok=True)

logging.basicConfig(
    filename=logs_dir / 'download_raster.log', 
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

data_dir = Path(__file__).parent.parent / 'data'
data_dir.mkdir(exist_ok=True)

raw_input = data_dir / 'raw'
raw_input.mkdir(exist_ok=True)

processed_input = data_dir / 'processed'
processed_input.mkdir(exist_ok=True)

csv = data_dir / 'input'
txt_file = csv / 'points.txt'
csv.mkdir(exist_ok=True)


px = 25
wcs = WebCoverageService('https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WCS/StandardResolution?SERVICE=WCS&REQUEST=GetCapabilities', version='1.0.0')


with open(txt_file, 'r') as fin:
  for lines in fin:
        x,y = lines.strip().split(',')
        url = f"https://uldk.gugik.gov.pl/?request=GetParcelByXY&xy={x},{y}"

        if Path(raw_input / f'raster_{x}_{y}_{px}.tif').exists():
            logging.info(f'File raster_{x}_{y}_{px}.tif already exists, skipping download.')
            continue

        time.sleep(1)
        with get(url) as response:
            wkb_hex = response.content.splitlines()[1]
            geom = wkb.loads(wkb_hex)
            bbox = geom.bounds
            box = [int(coord) for coord in bbox]

        response = wcs.getCoverage(
            identifier='Orthoimagery_StandardResolution', 
            bbox=box,   
            format='GeoTIFF',
            resx=px/100,
            resy=px/100,
            crs="EPSG:2180",
            )

        with open(raw_input / f'raster_{x}_{y}_{px}.tif', 'wb') as f:
            logging.info(f'Downloading raster data...raster_{x}_{y}_{px}.tif')
            f.write(response.read())
