from ddgs import DDGS

with DDGS() as ddgs:
    results = list(ddgs.text("current news today", max_results=3))
    for r in results:
        print(r['body'])