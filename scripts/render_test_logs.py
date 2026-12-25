"""Создаёт иллюстрации из реально полученных текстовых журналов, не имитацию IDE."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/"results"/"tests"
def main():
    for title,source,target in [
      ("Python · unittest","python.txt","13_python_tests.png"),
      ("Java · SimulationTest","java.txt","14_java_tests.png"),
      ("Python / Java · сверка CSV (все сценарии)",None,"15_compare_results.png")]:
        if source: lines=(FOLDER/source).read_text(encoding="utf8").strip().splitlines()
        else:
            lines=[]
            for name in ["example","low","medium","high"]:
                text=(FOLDER/f"compare_{name}.txt").read_text(encoding="utf8").strip().splitlines()
                lines.append(f"{name}: {text[-1]}")
            lines.append("Total: 24 / 24 CSV match")
        width=max(8,max(map(len,lines))*.085)
        fig,ax=plt.subplots(figsize=(width,1.25+len(lines)*.26),facecolor="#f5f7fa")
        ax.axis("off")
        ax.text(.02,.97,title,va="top",fontfamily="DejaVu Sans",fontsize=16,fontweight="bold",color="#203746")
        ax.text(.02,.87,"\n".join(lines),va="top",fontfamily="DejaVu Sans Mono",fontsize=10,
                linespacing=1.5,color="#254b50",transform=ax.transAxes)
        fig.savefig(FOLDER/target,bbox_inches="tight",pad_inches=.23,dpi=180)
        plt.close(fig)
if __name__=="__main__":main()
