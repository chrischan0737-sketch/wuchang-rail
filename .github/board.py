"""Fetch the WCN departures board. Only validated data goes to stdout."""
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time

URL = 'https://www.12036.com/stationname-wuchang'
TZ = dt.timezone(dt.timedelta(hours=8))


def text(fragment):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', fragment)).split())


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
        if (len(cells) != 6 or any(len(c) > 100 for c in cells)
                or not re.fullmatch('[A-Z0-9]{1,12}', cells[0])
                or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', cells[3])):
            raise ValueError(f'malformed departure row {len(rows)+1}')
        cells[4] = cells[4].replace('检检票口', '检票口')
        rows.append(cells)
    total = re.search(r'共\s*(\d+)\s*趟列车', plain)
    if not 1 <= len(rows) <= 1200 or (total and int(total[1]) != len(rows)):
        raise ValueError(f'rows={len(rows)} expected={total[1] if total else "1..1200"}')
    return dict(rows=rows, date=day, at=int(now*1000))


def request(attempt):
    url = URL if attempt == 1 else f'{URL}?refresh={time.time_ns()}'
    return subprocess.check_output([
        'curl', '-fsSL', '--connect-timeout', '6', '--max-time', '15',
        '--max-filesize', '2000000', '-H', 'Cache-Control: no-cache', url
    ], timeout=18).decode('utf-8')


def fetch(delays=(0, 3, 10, 20)):
    for attempt, delay in enumerate(delays, 1):
        if delay:
            time.sleep(delay)
        try:
            page = request(attempt)
            data = parse(page, time.time())
        except (ValueError, subprocess.SubprocessError, OSError) as exc:
            print(f'WCN attempt {attempt}/{len(delays)} rejected: {exc}', file=sys.stderr)
            continue
        print(f"WCN attempt {attempt}: date={data['date']} rows={len(data['rows'])}", file=sys.stderr)
        return data
    raise RuntimeError('No valid WCN response; last published snapshot retained')


if __name__ == '__main__':
    print(json.dumps(fetch(), ensure_ascii=False))
