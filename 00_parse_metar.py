"""
Parse .html METAR data from VIDP (New Delhi / Palam) into a comprehensive CSV.
Extracts all METAR fields into separate columns for fog analysis.
"""

import re
import csv
import sys
from pathlib import Path

INPUT_FILE = Path(r"c:\Users\vbv78\Desktop\IMD\2025-26\jan.html")
OUTPUT_FILE = Path(r"c:\Users\vbv78\Desktop\IMD\2025-26\jan_METAR.csv")

# Weather phenomena codes for identification
WEATHER_CODES = {
    'FG', 'MIFG', 'BCFG', 'PRFG', 'FZFG', 'BR', 'HZ', 'FU', 'DU', 'SA',
    'SN', 'RA', 'DZ', 'SG', 'GR', 'GS', 'IC', 'PE', 'PL', 'UP',
    'TS', 'SQ', 'FC', 'SS', 'DS', 'VA', 'PO',
    '+FG', '-FG', '+RA', '-RA', '+SN', '-SN', '+DZ', '-DZ',
    '+TSRA', '-TSRA', 'TSRA', '+TS', '-TS',
    'SHRA', '+SHRA', '-SHRA', 'SHSN', '+SHSN', '-SHSN',
    'FZRA', '+FZRA', '-FZRA', 'FZDZ', '+FZDZ', '-FZDZ',
    'BLSN', 'BLDU', 'BLSA', 'DRDU', 'DRSA', 'DRSN',
    'VCFG', 'VCTS', 'VCSH',
}

# Cloud type codes
CLOUD_CODES = {'FEW', 'SCT', 'BKN', 'OVC', 'NSC', 'NCD', 'SKC', 'CLR', 'CAVOK', 'VV///'}

def is_weather(token):
    """Check if a token is a weather phenomenon."""
    # Strip intensity prefix for matching
    clean = token.lstrip('+-')
    if token in WEATHER_CODES or clean in WEATHER_CODES:
        return True
    # Pattern: optional intensity + weather descriptors
    wx_pattern = re.match(r'^[+-]?(?:MI|BC|PR|DR|BL|SH|TS|FZ|VC)?(?:FG|BR|HZ|FU|DU|SA|SN|RA|DZ|SG|GR|GS|IC|PE|PL|UP|SQ|FC|SS|DS|VA|PO)+$', token)
    return wx_pattern is not None

def is_cloud(token):
    """Check if a token is a cloud layer or vertical visibility."""
    if token in ('NSC', 'NCD', 'SKC', 'CLR', 'CAVOK'):
        return True
    if token.startswith('VV'):
        return True
    if re.match(r'^(FEW|SCT|BKN|OVC)\d{3}(CB|TCU)?$', token):
        return True
    return False

def parse_metar(metar_str):
    """Parse a single METAR string into a dict of fields."""
    result = {
        'raw_metar': metar_str,
        'type': '',           # METAR or SPECI
        'station': '',        # ICAO station

        'datetime_group': '', # DDHHMMz

        'date': '',

        'time_utc': '',
        'is_nil': False,      # True if NIL
        'wind_direction': '', # degrees
        'wind_speed': '',     # knots
        'wind_gust': '',      # knots
        'visibility_m': '',   # meters
        'rvr_rwy28': '',      # RVR runway 28
        'rvr_rwy29': '',      # RVR runway 29
        'rvr_rwy10': '',      # RVR runway 10
        'rvr_other': '',      # any other RVR
        'weather': '',        # present weather phenomena
        'cloud_layers': '',   # cloud/VV info
        'temperature': '',    # degrees C
        'dewpoint': '',       # degrees C
        'qnh': '',            # QNH in hPa
        'trend': '',          # NOSIG, BECMG, TEMPO, etc.
        'wind_unit': 'KT',
    }
    
    metar_str = metar_str.strip().rstrip('=').strip()
    
    # Check for NIL
    if 'NIL' in metar_str:
        parts = metar_str.split()
        for p in parts:
            if p in ('METAR', 'SPECI'):
                result['type'] = p
            elif re.match(r'^[A-Z]{4}$', p) and p not in ('METAR', 'SPECI', 'NIL'):
                result['station'] = p
        result['is_nil'] = True
        return result
    
    tokens = metar_str.split()
    idx = 0
    
    # --- Type ---
    if idx < len(tokens) and tokens[idx] in ('METAR', 'SPECI'):
        result['type'] = tokens[idx]
        idx += 1
    
    
    
    # --- Station ---
    if idx < len(tokens) and re.match(r'^[A-Z]{4}$', tokens[idx]):
        result['station'] = tokens[idx]
        idx += 1
    
    # --- Date/Time group ---
    if idx < len(tokens) and re.match(r'^\d{6}Z$', tokens[idx]):
        dtg = tokens[idx]
        result['datetime_group'] = dtg
        result['date'] = dtg[:2]
        result['time_utc'] = dtg[2:6]
        idx += 1
    
    # --- AUTO ---
    if idx < len(tokens) and tokens[idx] == 'AUTO':
        idx += 1
    
    # --- Wind ---
    if idx < len(tokens):
        wind_match = re.match(r'^(\d{3}|VRB)(\d{2,3})(G(\d{2,3}))?(KT|MPS|KMH)$', tokens[idx])
        if wind_match:
            result['wind_direction'] = wind_match.group(1)
            result['wind_speed'] = wind_match.group(2)
            result['wind_gust'] = wind_match.group(4) or ''
            result['wind_unit'] = wind_match.group(5)
            idx += 1
    
    
    
    # --- Visibility ---
    if idx < len(tokens):
        vis_match = re.match(r'^(\d{4})$', tokens[idx])
        if vis_match:
            result['visibility_m'] = tokens[idx]
            idx += 1
        elif tokens[idx] == 'CAVOK':
            result['visibility_m'] = '9999'
            result['cloud_layers'] = 'CAVOK'
            idx += 1
    
    # --- RVR (multiple possible) ---
    rvr_entries = []
    while idx < len(tokens) and tokens[idx].startswith('R') and '/' in tokens[idx] and not is_weather(tokens[idx]):
        rvr_match = re.match(r'^R(\d{2}[LCR]?)/([PM]?\d{4}(?:[UDN])?)$', tokens[idx])
        if rvr_match:
            rwy = rvr_match.group(1)
            rvr_val = rvr_match.group(2)
            if rwy == '28':
                result['rvr_rwy28'] = rvr_val
            elif rwy == '29':
                result['rvr_rwy29'] = rvr_val
            elif rwy == '10':
                result['rvr_rwy10'] = rvr_val
            else:
                rvr_entries.append(f"R{rwy}/{rvr_val}")
            idx += 1
        else:
            break
    if rvr_entries:
        result['rvr_other'] = '; '.join(rvr_entries)
    
    # --- Weather phenomena (can be multiple tokens) ---
    wx_list = []
    while idx < len(tokens):
        tok = tokens[idx]
        if is_weather(tok):
            wx_list.append(tok)
            idx += 1
        else:
            break
    result['weather'] = ' '.join(wx_list)
    
    # --- Cloud layers (can be multiple tokens) ---
    cloud_list = []
    while idx < len(tokens):
        tok = tokens[idx]
        if is_cloud(tok):
            cloud_list.append(tok)
            idx += 1
        else:
            break
    result['cloud_layers'] = ' '.join(cloud_list) if cloud_list else result['cloud_layers']
    
    # --- Temperature/Dewpoint ---
    if idx < len(tokens):
        td_match = re.match(r'^(M?\d{2})/(M?\d{2})$', tokens[idx])
        if td_match:
            t = td_match.group(1)
            d = td_match.group(2)
            result['temperature'] = t.replace('M', '-')
            result['dewpoint'] = d.replace('M', '-')
            idx += 1
    
    # --- QNH ---
    if idx < len(tokens):
        qnh_match = re.match(r'^Q(\d{4})$', tokens[idx])
        if qnh_match:
            result['qnh'] = qnh_match.group(1)
            idx += 1
        elif re.match(r'^A\d{4}$', tokens[idx]):
            result['qnh'] = tokens[idx]
            idx += 1
    
    # --- Trend / Remarks (rest of message) ---
    if idx < len(tokens):
        result['trend'] = ' '.join(tokens[idx:])
    
    return result


def main():
    lines = INPUT_FILE.read_text(encoding='utf-8', errors='replace').splitlines()
    
    records = []
    sa_datetime = ''
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Capture the SA/SP timestamp line
        sa_match = re.match(r'^SA\t(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2})->', line)
        if sa_match:
            sa_datetime = sa_match.group(1).strip()
            # Skip :05 timestamps — only keep half-hour intervals (:00 and :30)
            time_part = sa_datetime.split()[-1]  # HH:MM
            if time_part.endswith(':05'):
                sa_datetime = ''  # mark to skip
            continue
        
        # Skip TAF lines (FT prefix)
        if line.startswith('FT\t') or line.startswith('TAF '):
            continue
        # Skip continuation lines for TAF
        if line.strip().startswith('BECMG') and not line.strip().startswith('METAR'):
            continue
        
        # Parse METAR/SPECI lines
        if line.startswith('METAR ') or line.startswith('SPECI '):
            # Skip if no valid SA timestamp (filtered out :05 rows)
            if not sa_datetime:
                continue
            
            parsed = parse_metar(line)
            
            # Derive full date and time from SA timestamp
            parts = sa_datetime.split()
            if len(parts) >= 2:
                parsed['full_date'] = parts[0]  # DD/MM/YYYY
                parsed['obs_time_utc'] = parts[1]  # HH:MM
            else:
                parsed['full_date'] = ''
                parsed['obs_time_utc'] = ''
            
            records.append(parsed)
            sa_datetime = ''  # reset
    
    # Define CSV columns
    columns = [
        'full_date',
        'obs_time_utc',
        'type',
        'station',
        'datetime_group',
        'wind_direction',
        'wind_speed',
        'wind_gust',
        'wind_unit',
        'visibility_m',
        'rvr_rwy28',
        'rvr_rwy29',
        'rvr_other',
        'weather',
        'cloud_layers',
        'temperature',
        'dewpoint',
        'qnh',
        'trend',
        'raw_metar',
    ]
    
    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        for rec in records:
            writer.writerow(rec)
    
    print(f"Done! Parsed {len(records)} METAR records.")
    print(f"Output: {OUTPUT_FILE}")
    
    # Print summary stats
    nil_count = sum(1 for r in records if r['is_nil'])
    valid_count = len(records) - nil_count
    
    # Weather breakdown
    wx_counter = {}
    for r in records:
        if r['weather']:
            for w in r['weather'].split():
                wx_counter[w] = wx_counter.get(w, 0) + 1
    
    print(f"\nSummary:")
    print(f"  Total records: {len(records)}")
    print(f"  Valid METARs:  {valid_count}")
    print(f"  NIL METARs:    {nil_count}")
    print(f"\nWeather phenomena frequency:")
    for wx, cnt in sorted(wx_counter.items(), key=lambda x: -x[1]):
        print(f"  {wx:8s}: {cnt}")


if __name__ == '__main__':
    main()
