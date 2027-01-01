"""Publish a validated snapshot from a disposable Actions checkout."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time

REF = 'refs/heads/board'
TZ = dt.timezone(dt.timedelta(hours=8))


def publish(snapshot, delays=(0, 3, 9, 18)):
    payload = snapshot.read_bytes()
    new = json.loads(payload)
    for attempt, delay in enumerate(delays, 1):
        time.sleep(delay)
        # Always fetch the existing branch. Never infer absence from a network error.
        fetch = subprocess.run(['git', 'fetch', '--depth=1', 'origin', REF])
        if fetch.returncode:
            print(f'Board fetch failed ({attempt}/{len(delays)})', file=sys.stderr)
            continue
        subprocess.run(['git', 'switch', '--detach', 'FETCH_HEAD'], check=True)
        target = Path('board.json')
        old = json.loads(target.read_bytes())
        if new['date'] != dt.datetime.now(TZ).date().isoformat():
            raise ValueError('Refusing a cross-day board')
        # The fallback may have published while we were fetching, or a previous
        # push may have succeeded even though the connection closed early.
        if (new.get('source') == 'liecheba' and not old.get('source')
                and old.get('date') == new['date'] and time.time()-old['at']/1000 < 1200):
            print('Keeping recent live departures')
            return
        if old['at'] >= new['at']:
            print('Remote board already current or newer')
            return
        target.write_bytes(payload)
        subprocess.run(['git', 'add', 'board.json'], check=True)
        subprocess.run(['git', '-c', 'user.name=github-actions[bot]', '-c',
                        'user.email=41898282+github-actions[bot]@users.noreply.github.com',
                        'commit', '-m', 'Refresh WCN departures'], check=True)
        if not subprocess.run(['git', 'push', 'origin', 'HEAD:' + REF]).returncode:
            return
        print(f'Board push failed ({attempt}/{len(delays)}), rechecking remote', file=sys.stderr)
    raise RuntimeError('Board publication failed after retries')


if __name__ == '__main__':
    from board import validate
    snapshot = Path(sys.argv[1])
    data = json.loads(snapshot.read_bytes())
    reference = data.get('source') == 'liecheba'
    fields = {'at','date','rows','source'} if reference else {'at','date','rows'}
    if set(data) != fields or not isinstance(data['at'], int) or not -60 <= time.time()-data['at']/1000 <= 1800:
        raise ValueError('Invalid timestamp or fields')
    if not isinstance(data['rows'],list) or not 1 <= len(data['rows']) <= 1200:
        raise ValueError('Invalid row count')
    for i,row in enumerate(data['rows']):
        if not isinstance(row,list):
            raise ValueError('Invalid row')
        validate(row,i)
        if reference and row[4:] != ['待确认','待确认']:
            raise ValueError('Reference cannot report live data')
    publish(snapshot)
