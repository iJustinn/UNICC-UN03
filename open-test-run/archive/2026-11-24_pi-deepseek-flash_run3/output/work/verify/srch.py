import re,html,subprocess,sys,urllib.parse
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
q=urllib.parse.quote(sys.argv[1]); eng=sys.argv[2] if len(sys.argv)>2 else 'bing'
if eng=='bing': u=f"https://www.bing.com/search?q={q}&mkt=en-US&setlang=en&count=15"
elif eng=='mojeek': u=f"https://www.mojeek.com/search?q={q}"
else: u=f"https://search.brave.com/search?q={q}"
t=subprocess.run(["curl","-sSL","-m","30","-A",UA,"-H","Accept-Language: en-US,en;q=0.9",u],capture_output=True,text=True).stdout
print(f"--- {eng} bytes {len(t)}")
# generic: pull h2 anchors
for m in re.finditer(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',t,re.S):
    url,ti=m.group(1),re.sub('<[^>]+>','',html.unescape(m.group(2)))
    print(f"* {ti[:95]}\n  {html.unescape(url)[:120]}")
