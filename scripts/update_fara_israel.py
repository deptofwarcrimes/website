#!/usr/bin/env python3
"""Create a searchable snapshot from DOJ's public FARA bulk files."""
import csv
import datetime as dt
import io
import json
from pathlib import Path
import urllib.request
import zipfile

BASE = 'https://efile.fara.gov/bulk/zip/'
FILES = {'principals': 'FARA_All_ForeignPrincipals.csv.zip',
         'registrants': 'FARA_All_Registrants.csv.zip',
         'documents': 'FARA_All_RegistrantDocs.csv.zip'}
OUTPUT = Path(__file__).resolve().parents[1] / 'docs/data/fara-israel.json'

def read_file(filename):
    request = urllib.request.Request(BASE + filename, headers={'User-Agent': 'FARA-Israel-research/1.0'})
    with urllib.request.urlopen(request, timeout=90) as response:
        payload = response.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = [name for name in archive.namelist() if name.lower().endswith('.csv')]
        if len(names) != 1:
            raise ValueError('Expected one CSV in ' + filename)
        with archive.open(names[0]) as data:
            return list(csv.DictReader(io.TextIOWrapper(data, encoding='iso-8859-1', newline='')))

def date_key(value):
    try:
        return dt.datetime.strptime(value, '%m/%d/%Y').date().isoformat()
    except ValueError:
        return ''

def main():
    raw = {key: read_file(filename) for key, filename in FILES.items()}
    registrants = {row['Registration Number'].strip(): row for row in raw['registrants']}
    matches = [row for row in raw['principals'] if row['Country/Location Represented'].strip().upper() == 'ISRAEL']
    records = {}
    for row in matches:
        number = row['Registration Number'].strip()
        if not number:
            raise ValueError('Israel principal missing registration number')
        if number not in registrants:
            raise ValueError('Missing registrant for Israel principal: ' + number)
        r = registrants[number]
        record = records.setdefault(number, {'number': number, 'name': r.get('Name', row['Registrant Name']).strip(),
            'registered': r.get('Registration Date', '').strip(), 'terminated': r.get('Termination Date', '').strip(),
            'principals': [], 'documents': []})
        principal = {'name': row['Foreign Principal'].strip(), 'registered': row['Foreign Principal Registration Date'].strip(),
                     'terminated': row['Foreign Principal Termination Date'].strip()}
        if principal not in record['principals']:
            record['principals'].append(principal)
    if not records:
        raise ValueError('No Israel records found; refusing to overwrite snapshot')
    for row in raw['documents']:
        number = row['Registration Number'].strip()
        # Blank-country filings are not assumed to concern Israel.
        if number in records and row['Foreign Principal Country'].strip().upper() == 'ISRAEL':
            url = row['URL'].strip()
            if not url.startswith('https://efile.fara.gov/'):
                continue
            records[number]['documents'].append({'date': row['Date Stamped'].strip(), 'type': row['Document Type'].strip(),
                                                 'principal': row['Foreign Principal Name'].strip(), 'url': url})
    for record in records.values():
        record['principals'].sort(key=lambda x: x['name'].casefold())
        record['documents'].sort(key=lambda x: date_key(x['date']), reverse=True)
    result = {'generated_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
              'sources': [BASE + FILES[k] for k in FILES],
              'records': sorted(records.values(), key=lambda x: x['name'].casefold())}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUTPUT.with_suffix('.tmp')
    temp.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    temp.replace(OUTPUT)
    print(f"Wrote {len(records)} registrants, {len(matches)} principal rows, {sum(len(r['documents']) for r in records.values())} Israel-tagged filings to {OUTPUT}")

if __name__ == '__main__':
    main()
