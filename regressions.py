"""Compare matched URL snapshots and write a CSV review queue to stdout."""
import csv,sys,io
from urllib.parse import urlsplit

header="url,status,indexable,canonical,clicks\n"
old="""https://example.org/book,200,yes,https://example.org/book,940
https://example.org/spa,200,yes,https://example.org/spa,310
https://example.org/rooms,200,yes,https://example.org/rooms,640
https://example.org/guide,200,yes,https://example.org/guide,24
"""
new="""https://example.org/book,404,no,,0
https://example.org/spa,200,no,https://example.org/spa,0
https://example.org/rooms,200,yes,https://example.org/,500
"""

def snapshot(stream):
    result={}
    for r in csv.DictReader(stream):
        u=r["url"]
        if u in result or urlsplit(u).scheme not in ("http","https") or r["indexable"] not in ("yes","no"):
            raise ValueError("Check URLs and indexability labels")
        r["status"],r["clicks"]=int(r["status"]),int(r["clicks"])
        if r["clicks"] < 0:
            raise ValueError("Clicks must be nonnegative")
        result[u]=r
    return result

def compare(a,b):
    for url,prior in a.items():
        now=b.get(url)
        def issue(priority,reason,owner,test):
            return priority,prior["clicks"],url,reason,owner,test
        if not now:
            yield issue("P2","Missing from export","SEO","Check crawl scope and fetch URL")
            continue
        if prior["status"]==200 and now["status"]!=200:
            bad=now["status"]>=400
            yield issue("P1" if bad else "P2","HTTP "+str(now["status"]),"Engineering","Verify target and internal links")
            continue
        if now["status"]==200:
            if prior["indexable"]=="yes" and now["indexable"]=="no":
                yield issue("P1","Lost indexability","SEO","Inspect headers and rendered directives")
            if prior["canonical"]!=now["canonical"]:
                yield issue("P2","Canonical changed","SEO","Compare intended target and live canonical")

if __name__=="__main__":
    if len(sys.argv)==1:
        a,b=[snapshot(io.StringIO(header+x)) for x in (old,new)]
    elif len(sys.argv)==3:
        with open(sys.argv[1],encoding="utf-8-sig") as f,open(sys.argv[2],encoding="utf-8-sig") as g:
            a,b=snapshot(f),snapshot(g)
    else:
        sys.exit("Pass two CSV paths or no arguments")
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["priority","baseline_clicks","url","finding","owner","verify"])
    writer.writerows(sorted(compare(a,b),key=lambda r:(r[0],-r[1],r[2])))
