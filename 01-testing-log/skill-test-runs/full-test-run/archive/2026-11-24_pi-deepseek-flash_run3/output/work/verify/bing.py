import re,html,subprocess,sys,urllib.parse
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
q=sys.argv[1]
u="https://www.bing.com/search?q="+urllib.parse.quote(q)+"&count=20"
t=subprocess.run(["curl","-sSL","-m","30","-A",UA,u],capture_output=True,text=True).stdout
for m in re.finditer(r'<li class="b_algo".*?</li>',t,re.S):
    blk=m.group(0)
    hm=re.search(r'<h2><a href="([^"]+)"[^>]*>(.*?)</a>',blk,re.S)
    if not hm: continue
    url=html.unescape(hm.group(1)); title=re.sub('<[^>]+>','',html.unescape(hm.group(2)))
    sn=re.search(r'<p[^>]*>(.*?)</p>',blk,re.S); snip=re.sub('<[^>]+>','',html.unescape(sn.group(1)))[:220] if sn else ''
    print(f"* {title[:100]}\n  {url[:120]}\n  {snip}\n")
