"""Воспроизводимые синтетические сценарии. Состав компаний одинаков в трёх нагрузках."""
import csv
import random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TABLES = [(1,4),(2,2),(3,6),(4,4),(5,2),(6,6)]
def save(dirpath, requests):
    dirpath.mkdir(parents=True, exist_ok=True)
    for name, header, rows in [
        ("tables.csv", ["id","capacity"], TABLES),
        ("requests.csv", ["id","arrival","size","duration","tariff"], requests),
    ]:
        with (dirpath/name).open("w",newline="",encoding="utf8") as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(header);w.writerows(rows)
def main():
    save(ROOT/"scenarios"/"example", [
        (1,0,2,60,"standard"),(2,0,6,95,"capped"),(3,3,3,155,"capped"),
        (4,5,2,45,"standard"),(5,7,5,80,"standard"),(6,10,1,30,"standard"),
        (7,20,3,70,"standard"),(8,40,2,60,"capped"),(9,60,4,45,"standard"),
        (10,60,2,165,"capped"),(11,96,7,30,"standard")
    ])
    r=random.Random(42)
    attributes=[(r.choices([1,2,3,4,5,6],[1,4,3,3,1,1])[0],
                 r.randint(30,180),r.choice(["standard","standard","capped"])) for _ in range(120)]
    for level,(lo,hi) in {"low":(30,45),"medium":(12,20),"high":(5,9)}.items():
        t=0; rng=random.Random(2026); rows=[]
        for i,(size,duration,tariff) in enumerate(attributes,1):
            if i>1:t+=rng.randint(lo,hi)
            rows.append((i,t,size,duration,tariff))
        save(ROOT/"scenarios"/"experiments"/level, rows)
if __name__=="__main__":main()
