import datetime,json,re,urllib.request,xml.etree.ElementTree as ET
from html.parser import HTMLParser
class Desc(HTMLParser):
 def __init__(self):super().__init__();self.img='';self.text=[]
 def handle_starttag(self,tag,attrs):
  if tag=='img' and not self.img:self.img=dict(attrs).get('src','')
 def handle_data(self,d):
  if d.strip():self.text.append(d.strip())
def run():
 req=urllib.request.Request('https://www.auto.ge/en/rss-feed/category/listings/',headers={'User-Agent':'NikoMotorsRSS/1.0'})
 with urllib.request.urlopen(req,timeout=25) as response:root=ET.fromstring(response.read())
 rows=[]
 for el in root.findall('./channel/item'):
  p=Desc();p.feed(el.findtext('description',''));fields={}
  for i,t in enumerate(p.text[:-1]):
   if t.endswith(':'):fields[t[:-1]]=p.text[i+1]
  price=fields.get('Price','');m=re.search(r'[0-9][0-9 ,]*(?:[.][0-9]+)?',price)
  link=el.findtext('link','')
  if '$' not in price or not m or fields.get('For')!='Sale' or not link.startswith('https://www.auto.ge/'):continue
  rows.append(dict(title=el.findtext('title',''),year=fields.get('Built',''),city=fields.get('Location',''),mileage=fields.get('Mileage',''),customs=fields.get('Customs',''),price=round(float(m.group().replace(',','').replace(' ',''))),source='Auto.ge',url=link,image=p.img,feed=True,posted=el.findtext('pubDate','')))
 if not rows:raise RuntimeError('No valid priced sale listings in official RSS; retaining previous feed')
 with open('feed.json','w',encoding='utf-8') as f:json.dump({'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'listings':rows},f,ensure_ascii=False,indent=2)
if __name__=='__main__':run()
