import json,re,sys
from pathlib import Path
def words(s):
    return re.findall(r"[а-яa-z0-9]+",s.lower().replace("ё","е"))
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):
            nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=nxt
    return row[-1]
for folder in sys.argv[1:]:
    path=Path(folder)/"speech-check.json"
    if not path.exists():
        continue
    report=json.loads(path.read_text(encoding="utf-8"))
    errors=sum(distance(words(x["expected"]),words(x["heard"])) for x in report)
    total=sum(len(words(x["expected"])) for x in report)
    print(folder, errors,total,round(errors/total*100,1))
