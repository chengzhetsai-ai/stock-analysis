import csv, io, json, urllib.request, datetime, pathlib, time, sys
from zoneinfo import ZoneInfo
ROOT=pathlib.Path(__file__).resolve().parent
DATA=ROOT/'data'; DATA.mkdir(exist_ok=True)
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=60) as r: return r.read().decode('utf-8-sig')
def number(x):
    try: return float(str(x).replace(',','').strip())
    except ValueError: return None
def collect(day):
    obj=json.loads(fetch('https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date='+day.strftime('%Y%m%d')+'&type=ALLBUT0999&response=json'))
    rows=[]
    for t in obj.get('tables',[]):
        f=t.get('fields',[])
        if not all(k in f for k in ['證券代號','證券名稱','收盤價','成交股數']): continue
        for r in t['data']:
            d=dict(zip(f,r)); code=d['證券代號'].strip()
            if not code.isalnum(): continue
            rows.append(dict(code=code,name=d['證券名稱'].strip(),date=day.isoformat(),open=number(d.get('開盤價')),high=number(d.get('最高價')),low=number(d.get('最低價')),close=number(d.get('收盤價')),volume=number(d.get('成交股數')),amount=number(d.get('成交金額')),trades=number(d.get('成交筆數')),source='TWSE'))
    if not rows:
        print(day,obj.get('stat','no data')); return False
    (DATA/(day.isoformat()+'.json')).write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8'); return True
if __name__=='__main__':
    today=datetime.datetime.now(ZoneInfo('Asia/Taipei')).date(); days=max(1,min(90,int(sys.argv[1]) if len(sys.argv)>1 else 7)); errors=[]
    for i in reversed(range(days)):
        day=today-datetime.timedelta(days=i)
        if day.weekday()>4 or (DATA/(day.isoformat()+'.json')).exists(): continue
        try: collect(day)
        except Exception as e: errors.append(str(day)+': '+str(e))
        time.sleep(3)
    files=sorted(p.stem for p in DATA.glob('????-??-??.json'))
    (DATA/'index.json').write_text(json.dumps({'dates':files,'updated':datetime.datetime.now(ZoneInfo('Asia/Taipei')).isoformat(),'errors':errors}),encoding='utf-8')
    print('Available dates:',len(files),'Errors:',errors)
    if not files: sys.exit(1)
