import json,re,pathlib
s=pathlib.Path('work/eu_reference_model.json').read_text(encoding='utf-8')
urls=list(dict.fromkeys(re.findall(r'(?:https?:)?//[^"\s<>]+',s)))
print('\n'.join(x for x in urls if any(t in x.lower() for t in ('360','studio','product-assets','factsheet'))))
print('\n'.join(re.findall(r'.{0,120}(?:360|spin|rotate).{0,200}',s)))
