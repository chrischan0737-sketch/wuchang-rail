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

    def test_exhausted(self):
        with patch('board.request', return_value=''), self.assertRaises(RuntimeError):
            board.fetch((0,0))


if __name__ == '__main__':
    unittest.main(buffer=True)
