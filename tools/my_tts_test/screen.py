"""미얀마어 듣기 화면 검사 — python3 tools/my_tts_test/screen.py <ID> [장,장…]   모든 문장의 노란 표시가 소리의 문장과 같은지(컴퓨터 문단마다·휴대폰 문장마다). 서버 둘을 먼저 켤 것 — docs/guides/my-tts.md"""
import asyncio,json,sys,glob,re,unicodedata
from playwright.async_api import async_playwright
B=sys.argv[1]; ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None; R='dist/my/data/'
L=lambda s:''.join(c for c in s if unicodedata.category(c)[0] in 'LMN')
S="""()=>{const h=CSS.highlights.get('rd-sent'),L=h?[...h]:[],R=L[0]&&L[0].getBoundingClientRect();return {t:L.map(r=>r.toString()).join(''),top:R&&Math.round(R.top),bot:R&&Math.round(R.bottom)}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for f in sorted(glob.glob(f'{R}{B}.mau-*.json')):
      n=re.search(r'mau-(\d+)',f)[1]
      if ONLY and n not in ONLY: continue
      d=json.load(open(f)); X=[x for q in d for x in q[4]]
      for nm,vw,vm in (('pc',1280,'para'),('m',390,'sent')):
        pg=await b.new_page(viewport={'width':vw,'height':800}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:200])); await pg.add_init_script(f"localStorage.setItem('dd-my-vm','{vm}')")
        await pg.goto(f'http://localhost:4399/my/read/{B}/{n}/?mau=0'); await pg.wait_for_function("window.maPl&&!maPl.hidden&&CSS.highlights.has('rd-sent')",timeout=15000); await pg.wait_for_timeout(300)
        if await pg.evaluate("maPl.querySelector('.pp').textContent")=='❚❚': await pg.click('#maPl .pp')
        over=await pg.evaluate('document.documentElement.scrollWidth-innerWidth'); miss=[]
        # 재생을 멈춰도 '다음'은 소리를 틀므로 문장 차례를 따라가며 봄(짧은 문장은 저절로 넘어갈 수 있어 차례 맞추기)
        i=0
        for k in range(len(X)):
          s=await pg.evaluate(S)
          if not (s['t'] and L(s['t'])==L(X[k][1])): 
            await pg.wait_for_timeout(120); s=await pg.evaluate(S)
            if not (s['t'] and L(s['t'])==L(X[k][1])): miss.append((k,X[k][1][:30],s['t'][:30]))
          if s['top'] is not None and (s['bot']<60 or s['top']>740):
            await pg.wait_for_timeout(800); s=await pg.evaluate(S)
            if s['bot']<60 or s['top']>740: miss.append((k,'밖',s['top'],s['bot']))
          if k<len(X)-1: await pg.click('#maPl [data-k=next]'); await pg.wait_for_timeout(60)
        print(B,n,nm,vm,'문장',len(X),'어긋남',len(miss),miss[:4],'넘침',over,er); await pg.close()
    await b.close()
asyncio.run(main())
