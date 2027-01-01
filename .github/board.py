"""Fetch the WCN departures board. Only validated data goes to stdout."""
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time

from urllib.parse import quote

NAME = quote('武昌')
API = 'https://www.12036.com:8095/station/' + NAME
URL = 'https://www.12036.com/stationname-wuchang?stationName=' + NAME
TZ = dt.timezone(dt.timedelta(hours=8))


def text(fragment):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', fragment)).split())


def validate(cells, index):
    if (len(cells) != 6 or any(not isinstance(c, str) or len(c) > 100 for c in cells)
            or not re.fullmatch('[A-Z0-9]{1,12}', cells[0])
            or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', cells[3])):
        raise ValueError(f'malformed departure row {index}')
    for i in (4, 5):
        if cells[i].strip() in ('', '-', '--', '—'):
            cells[i] = '待确认'
    cells[4] = cells[4].replace('检检票口', '检票口')


def parse_api(page, now):
    payload = json.loads(page)
    if not isinstance(payload, dict) or payload.get('station') != '武昌':
        raise ValueError('station name mismatch: expected 武昌')
    rows = payload.get('data')
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1200:
        raise ValueError('invalid station data')
    local = dt.datetime.fromtimestamp(now, TZ)
    dates = set()
    for index, cells in enumerate(rows, 1):
        if not isinstance(cells, list) or len(cells) != 6 or not isinstance(cells[3], str):
            raise ValueError(f'invalid API row {index}')
        departure = dt.datetime.strptime(cells[3], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
        dates.add(departure.date())
        if not -2 <= (departure-local).total_seconds()/3600 <= 12:
            raise ValueError(f'departure outside rolling window: {departure}')
        cells[3] = departure.strftime('%H:%M')
        if cells[4] is None:
            cells[4] = '待确认'
        if cells[5] is None or cells[5] == '':
            cells[5] = '待确认'
        validate(cells, index)
    if local.date() not in dates and local.hour < 22:
        raise ValueError('no departures for current date')
    return dict(rows=rows, date=local.date().isoformat(), at=int(now*1000))


def parse(page, now):
    today = dt.datetime.fromtimestamp(now, TZ).date().isoformat()
    plain = text(page)
    date = re.search(r'更新日期\s*[:：]?\s*(\d{4}-\d{1,2}-\d{1,2})(?!\d)', plain)
    station = re.search(r'电报码\s*[:：]?\s*([A-Za-z]{3})(?![A-Za-z])', plain)
    day = date[1] if date else 'missing'
    code = station[1] if station else 'missing'
    if day != today or code != 'WCN':
        raise ValueError(f'date={day} expected={today} station={code} expected=WCN')
    rows = []
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', page, re.S | re.I):
        cells = [text(c) for c in re.findall(r'<td\b[^>]*>(.*?)</td>', row, re.S | re.I)]
        if not cells:
            continue
        validate(cells, len(rows)+1)
        rows.append(cells)
    total = re.search(r'共\s*(\d+)\s*趟列车', plain)
    if not 1 <= len(rows) <= 1200 or (total and int(total[1]) != len(rows)):
        raise ValueError(f'rows={len(rows)} expected={total[1] if total else "1..1200"}')
    return dict(rows=rows, date=day, at=int(now*1000))


def request(attempt):
    # Keep the station URL stable so a shared 10-minute page can serve
    # departures even while the station API is unavailable.
    url = API if attempt % 2 else URL
    # The station page can wait a full minute for its own upstream.
    # Keep fast failure on the separate API and bound each job to two pairs.
    limit = 15 if attempt % 2 else 80
    return subprocess.check_output([
        'curl', '-fsS', '--connect-timeout', '6', '--max-time', str(limit),
        '--max-filesize', '2000000', '-H', 'Cache-Control: no-cache', url
    ], timeout=limit + 5).decode('utf-8')


REFERENCE = 'https://www.liecheba.com/hubei/wuchang.html'


def reference():
    page = subprocess.check_output([
        'curl', '-fsS', '--connect-timeout', '6', '--max-time', '15',
        '--max-filesize', '2000000', REFERENCE
    ], timeout=20).decode('utf-8')
    return parse_reference(page, time.time())


def parse_reference(page, now):
    local = dt.datetime.fromtimestamp(now, TZ)
    stamp = re.search(r'武昌站列车更新时间：([0-9-]{10} [0-9:]{8})', page)
    if not stamp or not re.search(r'<title>武昌站\s+武昌列车时刻表[^<]*列车吧</title>', page):
        raise ValueError('missing Wuchang reference metadata')
    updated = dt.datetime.strptime(stamp[1], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
    if not -300 <= now-updated.timestamp() <= 86400:
        raise ValueError('outdated Wuchang timetable')
    departures = {}
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', page, re.S | re.I):
        c = [text(cell) for cell in re.findall(r'<td\b[^>]*>(.*?)</td>', row, re.S | re.I)]
        if len(c) != 9 or c[4] != '武昌' or not c[2] or not c[7] or c[7] == '武昌':
            continue
        clock = c[6].split('(')[0].strip()
        record = [c[0], c[2], c[7], clock, '待确认', '待确认']
        try:
            validate(record, len(departures)+1)
        except ValueError:
            continue
        minutes = (int(clock[:2])*60+int(clock[3:])-local.hour*60-local.minute) % 1440
        if minutes < 480:
            departures.setdefault((minutes,c[2],c[7]),record)
    rows = [departures[key] for key in sorted(departures)]
    if not 1 <= len(rows) <= 1200:
        raise ValueError('invalid reference departures')
    return dict(source='liecheba', rows=rows, date=local.date().isoformat(), at=int(now*1000))


def fetch(delays=(0, 1)):
    for attempt, delay in enumerate(delays, 1):
        if delay:
            time.sleep(delay)
        source = 'station-name' if attempt % 2 else 'station-html'
        try:
            page = request(attempt)
            data = (parse_api if attempt % 2 else parse)(page, time.time())
        except (ValueError, subprocess.SubprocessError, OSError) as exc:
            print(f'WCN {source} attempt {attempt}/{len(delays)} rejected: {exc}', file=sys.stderr)
            continue
        print(f"WCN {source} attempt {attempt}: date={data['date']} rows={len(data['rows'])}", file=sys.stderr)
        return data
    try:
        return reference()
    except (ValueError, subprocess.SubprocessError, OSError) as exc:
        raise RuntimeError('No valid WCN response; last published snapshot retained') from exc


if __name__ == '__main__':
    print(json.dumps(fetch(), ensure_ascii=False))
