import json, time, re, subprocess, html, datetime
url='https://www.12036.com/stationname-wuchang'
def parse(s):
 rows=[]
 for row in re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S|re.I):
  r=[html.unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>',row,re.S|re.I)]
  if len(r)==6 and re.fullmatch('[A-Z0-9]+',r[0]) and re.fullmatch(r'\d\d:\d\d',r[3]):rows.append(r)
 if not rows:raise ValueError()
 return dict(rows=rows,date=re.search(r'更新日期：\s*([0-9-]+)',s)[1],at=int(time.time()*1000))

page = subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','15',url]).decode()
data = parse(page)
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()
if data['date'] != today.isoformat() or '电报码 WCN' not in page:
    raise ValueError('Unexpected board date or station')
for row in data['rows']:
    row[4] = row[4].replace('检检票口','检票口')
print(json.dumps(data,ensure_ascii=False))
