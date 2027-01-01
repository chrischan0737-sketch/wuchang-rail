import datetime as dt
import unittest
from unittest.mock import patch
import board

NOW = dt.datetime(2026, 12, 13, 0, 1, tzinfo=board.TZ).timestamp()
PAGE = """更新日期：2026-12-13 · 共 <b>1</b> 趟列车 · 电报码&nbsp;<b>WCN</b>
<table><tr><td>Z12</td><td>武昌</td><td>北京</td><td>06:25</td>
<td>检检票口 2</td><td>正点</td></tr></table>"""


class BoardTest(unittest.TestCase):
    def test_exact_name(self):
        row = ['Z12','武昌','北京','2026-12-13 06:25:00','检检票口 2','正点']
        payload = board.json.dumps(dict(station='武昌', data=[row]), ensure_ascii=False)
        self.assertEqual(board.parse_api(payload,NOW)['rows'][0][3:5], ['06:25','检票口 2'])
        self.assertEqual(board.parse_api(payload.replace('"正点"', 'null'),NOW)['rows'][0][5], '待确认')
        for bad in [payload.replace('武昌','五常'),payload.replace('12-13','12-12'), '{}']:
            with self.assertRaises(ValueError):
                board.parse_api(bad,NOW)
        with self.assertRaises(ValueError):
            board.parse(PAGE.replace('WCN','WCB'),NOW)

    def test_reject_bad_pages(self):
        for old, new in [('WCN','WHN'), ('WCN','WCNA'), ('12-13','12-12'),
                         ('06:25','24:60'), ('>1<','>2<'), ('更新日期','')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                board.parse(PAGE.replace(old,new), NOW)

    @patch('board.time.time', return_value=NOW)
    def test_retry(self, clock):
        with patch('board.request', side_effect=[OSError(), PAGE.replace('WCN','WHN'),
                                                PAGE.replace('12-13','12-12'), PAGE]):
            data = board.fetch((0,0,0,0))
            self.assertEqual(data['at'], int(NOW*1000))
            self.assertEqual(data['rows'][0][4], '检票口 2')

    @patch('board.subprocess.check_output', return_value=PAGE.encode())
    def test_html_has_time_for_upstream(self, run):
        for attempt, limit in [(1, 15), (2, 80)]:
            board.request(attempt)
            args, opts = run.call_args
            command = args[0]
            self.assertEqual(command[command.index('--max-time')+1], str(limit))
            self.assertGreater(opts['timeout'], limit)
            self.assertEqual(command[-1], board.API if attempt == 1 else board.URL)

    @patch('board.time.time', return_value=NOW)
    def test_reference(self, clock):
        header = '<title>武昌站 武昌列车时刻表 列车吧</title>武昌站列车更新时间：2026-12-12 23:00:00'
        row = '<tr>' + ''.join('<td>'+x+'</td>' for x in
            ['Z12','直达','武汉','00:01','武昌','00:20','00:23 (当日)','长沙','03:00']) + '</tr>'
        page = header + row + row.replace('Z12','Z13') + row.replace('长沙','武昌')
        with patch('board.request',side_effect=OSError()),patch('board.subprocess.check_output',return_value=page.encode()):
            data = board.fetch((0,0))
        self.assertEqual(data['source'],'liecheba')
        self.assertEqual(data['rows'],[['Z12','武汉','长沙','00:23','待确认','待确认']])
        for bad in [page.replace('武昌','五常'),page.replace('12-12','12-10'),page.replace('00:23','27:01')]:
            with self.assertRaises(ValueError):
                board.parse_reference(bad,NOW)

    @patch('board.reference',side_effect=OSError())
    def test_exhausted(self, reference):
        with patch('board.request', return_value=''), self.assertRaises(RuntimeError):
            board.fetch((0,0))



class PublishTest(unittest.TestCase):
    def simulate(self, fetches, pushes, timestamps, date=None):
        import publish_board as pub
        from unittest.mock import Mock
        self.commands = []
        fetches, pushes = iter(fetches), iter(pushes)

        def git(args, **kwargs):
            self.commands.append('commit' if 'commit' in args else args[1])
            code = next(fetches) if args[1] == 'fetch' else next(pushes) if args[1] == 'push' else 0
            return Mock(returncode=code)

        snapshot, target = Mock(), Mock()
        snapshot.read_bytes.return_value = board.json.dumps(dict(
            at=20, date=date or dt.datetime.now(pub.TZ).date().isoformat())).encode()
        target.read_bytes.side_effect = [board.json.dumps(dict(at=t)) for t in timestamps]
        with patch.object(pub, 'Path', return_value=target), patch.object(pub.subprocess, 'run', git):
            pub.publish(snapshot, (0, 0, 0))

    def test_network_failure_does_not_create_branch(self):
        self.simulate([128, 0], [0], [10])
        self.assertEqual(self.commands, ['fetch', 'fetch', 'switch', 'add', 'commit', 'push'])
        with self.assertRaises(RuntimeError):
            self.simulate([128]*3, [], [])
        self.assertEqual(self.commands, ['fetch']*3)

    def test_push_rechecks_remote(self):
        for timestamp in (20, 21):
            self.simulate([0, 0], [1], [10, timestamp])
            self.assertEqual(self.commands.count('push'), 1)
        self.simulate([0, 0], [1, 0], [10, 15])
        self.assertEqual(self.commands.count('push'), 2)

    def test_midnight(self):
        with self.assertRaises(ValueError):
            self.simulate([0], [], [10], '2000-01-01')
        self.assertNotIn('push', self.commands)


if __name__ == '__main__':
    unittest.main(buffer=True)
