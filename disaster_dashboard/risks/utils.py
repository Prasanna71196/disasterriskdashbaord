# risks/utils.py
import requests
import logging
from datetime import datetime, timedelta
from django.utils import timezone

logger = logging.getLogger(__name__)


def fetch_usgs_earthquakes(min_magnitude=2.5, hours_back=24):
    """
    Fetch recent earthquakes from USGS API.

    Returns a list of dicts:
      {
        'magnitude', 'place', 'latitude', 'longitude', 'depth', 'time'
      }
    """
    base_url = "https://earthquake.usgs.gov/fdsnws/event/1/query"

    end_time = timezone.now()
    start_time = end_time - timedelta(hours=hours_back)

    params = {
        'format': 'geojson',
        'starttime': start_time.strftime('%Y-%m-%dT%H:%M:%S'),
        'endtime': end_time.strftime('%Y-%m-%dT%H:%M:%S'),
        'minmagnitude': min_magnitude,
        'limit': 50,
        'orderby': 'time',
    }

    try:
        resp = requests.get(base_url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        quakes = []
        for feature in data.get('features', []):
            props = feature.get('properties', {})
            geom = feature.get('geometry', {})
            coords = geom.get('coordinates', [None, None, None])

            quakes.append({
                'magnitude': props.get('mag') or 0,
                'place': props.get('place') or 'Unknown',
                'latitude': coords[1],
                'longitude': coords[0],
                'depth': coords[2],
                'time': props.get('time'),
            })

        logger.info(f"Fetched {len(quakes)} earthquakes from USGS")
        return quakes

    except Exception as e:
        logger.error(f"Error fetching USGS earthquakes: {e}")
        return []
