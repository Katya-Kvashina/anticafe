"""Расчёт показателей на общем временном горизонте, графики по CSV."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"/"analytics"
LEVELS=("low","medium","high"); STRATEGIES=("first","best","worst")
NAMES={"first":"First Fit","best":"Best Fit","worst":"Worst Fit"}
COLORS={"first":"#486581","best":"#178B80","worst":"#C66C42"}
LABELS=["Низкая","Средняя","Высокая"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,"axes.spines.right":False,
    "axes.titleweight":"bold","axes.labelcolor":"#263746","xtick.color":"#263746","ytick.color":"#263746",
    "axes.edgecolor":"#9CAAB5","figure.facecolor":"white"})
def read(path):
    with path.open(newline="",encoding="utf8") as f:return list(csv.DictReader(f))
def savefig(fig,name):
    fig.tight_layout()
    fig.savefig(OUT/name,dpi=180,bbox_inches="tight",pad_inches=.18)
    plt.close(fig)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=[]; timelines={}
    for level in LEVELS:
        scenario=ROOT/"scenarios"/"experiments"/level
        reqs=read(scenario/"requests.csv")
        horizon=max(int(r["arrival"])+int(r["duration"]) for r in reqs)
        capacity=sum(int(r["capacity"]) for r in read(scenario/"tables.csv"))
        for strategy in STRATEGIES:
            folder=ROOT/"results"/"experiments"/level/"python"
            v=read(folder/f"{strategy}_visits.csv"); t=read(folder/f"{strategy}_timeline.csv")
            served=[r for r in v if r["status"]=="paid"]
            timeline=[{k:int(value) for k,value in r.items()} for r in t]
            if timeline[-1]["minute"]<horizon:timeline.append(dict(timeline[-1],minute=horizon))
            guest_min=sum(x["occupied_seats"]*(y["minute"]-x["minute"]) for x,y in zip(timeline,timeline[1:]))
            reserved_min=sum(x["reserved_seats"]*(y["minute"]-x["minute"]) for x,y in zip(timeline,timeline[1:]))
            assert guest_min==sum(int(r["size"])*int(r["duration"]) for r in served)
            assert guest_min<=reserved_min<=capacity*horizon
            assert timeline[-1]["revenue_kop"]==sum(int(r["amount_kop"]) for r in served)
            rows.append(dict(level=level,strategy=strategy,requests=len(v),served_groups=len(served),
                served_guests=sum(int(r["size"]) for r in served),total_guests=sum(int(r["size"]) for r in v),
                served_pct=round(100*len(served)/len(v),2),
                revenue_rub=round(timeline[-1]["revenue_kop"]/100,2),
                occupancy_pct=round(100*guest_min/(capacity*horizon),2),
                seat_efficiency_pct=round(100*guest_min/reserved_min,2) if reserved_min else 0,
                horizon_min=horizon))
            timelines[level,strategy]=timeline
    with (OUT/"summary.csv").open("w",newline="",encoding="utf8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)
    def grouped(key,ylabel,title,filename,percent=False):
        fig,ax=plt.subplots(figsize=(8.8,4.9))
        for j,s in enumerate(STRATEGIES):
            vals=[next(r[key] for r in rows if r["level"]==l and r["strategy"]==s) for l in LEVELS]
            bars=ax.bar([i+(j-1)*.23 for i in range(3)],vals,.22,label=NAMES[s],color=COLORS[s])
            ax.bar_label(bars,labels=[f"{v:.1f}" if percent else f"{v:,.0f}".replace(","," ") for v in vals],padding=3,fontsize=9)
        ax.set_xticks(range(3),LABELS);ax.set_xlabel("Интенсивность поступления компаний")
        ax.set_ylabel(ylabel);ax.set_title(title,loc="left",pad=30)
        ax.legend(loc="lower left",bbox_to_anchor=(0,1.005),ncol=3,frameon=False)
        ax.grid(axis="y",alpha=.22);ax.set_axisbelow(True)
        ax.set_ylim(0, max(115 if percent else 1,max(r[key] for r in rows)*1.2))
        savefig(fig,filename)
    grouped("served_pct","Доля обслуженных компаний, %","Обслуживание входящего потока","served.png",True)
    grouped("seat_efficiency_pct","Использование закреплённых мест, %","Эффективность рассадки","seat_efficiency.png",True)
    grouped("revenue_rub","Условная выручка, руб.","Выручка от завершённых посещений","revenue.png")
    grouped("occupancy_pct","Средняя загрузка всех мест, %","Загрузка заведения","occupancy.png",True)
    fig,ax=plt.subplots(figsize=(10,4.7))
    for s in STRATEGIES:
        t=timelines["high",s];ax.step([r["minute"] for r in t],[r["occupied_seats"] for r in t],
                where="post",label=NAMES[s],color=COLORS[s],alpha=.85,linewidth=1.6)
    ax.axhline(24,ls="--",color="#777",lw=1,label="Вместимость (24)")
    ax.set(xlabel="Время модели, мин",ylabel="Занятые гостями места",ylim=(0,26))
    ax.set_title("Динамика загрузки при высокой интенсивности",loc="left",pad=29)
    ax.legend(loc="lower left",bbox_to_anchor=(0,1.005),ncol=4,frameon=False,fontsize=9)
    ax.grid(alpha=.2);savefig(fig,"timeline.png")
    for r in rows:print(r)
if __name__=="__main__":main()
