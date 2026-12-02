"""Bounded archive readiness probe; not an observational extraction."""
import json
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from urllib.request import urlopen

PROBES = {
    'IRSA TAP schema': ('https://irsa.ipac.caltech.edu/TAP/sync', {
        'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
        'QUERY': "SELECT TOP 5 column_name,unit FROM TAP_SCHEMA.columns WHERE table_name='euclid_dr1_mer_catalogue_deep_survey'"}),
    'CDS Chandra sample': ('https://vizier.cds.unistra.fr/viz-bin/asu-tsv', {
        '-source': 'J/ApJS/228/2/sources', '-out.max': '5'}),
    'IRSA S3 listing': ('https://nasa-irsa-euclid-dr1.s3.amazonaws.com/', {
        'list-type': '2', 'max-keys': '1'}),
}

def probe(item):
    name, (base, params) = item
    url = base + '?' + urlencode(params)
    result = {'probe': name, 'url': url, 'data_validated': False}
    try:
        with urlopen(url, timeout=10) as response:
            result.update(http_status=response.status, preview=response.read(1024).decode('utf-8', errors='replace'))
    except OSError as error:
        result.update(error_type=type(error).__name__, error=str(error))
    return result

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        print(json.dumps(list(pool.map(probe, PROBES.items())), indent=2))
