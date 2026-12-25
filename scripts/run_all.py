"""Сквозная проверка: компиляция, тесты, сценарии, сравнение и аналитика."""
from pathlib import Path
import shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/"results"
BUILD=ROOT/"java"/"target"/"classes"
def run(args,log=None):
    result=subprocess.run([str(a) for a in args],cwd=ROOT,text=True,encoding="utf8",errors="replace",
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(result.stdout,end="")
    if log:
        log.parent.mkdir(parents=True,exist_ok=True)
        log.write_text(result.stdout,encoding="utf8")
    result.check_returncode()
def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    logdir=RESULTS/"tests"
    run([sys.executable,"-m","unittest","discover","-s","python","-v"],logdir/"python.txt")
    javac=[shutil.which("javac")] if shutil.which("javac") else ["java","-m","jdk.compiler/com.sun.tools.javac.Main"]
    run([*javac,"-encoding","UTF-8","-d",BUILD,*sorted((ROOT/"java"/"src").rglob("*.java"))],logdir/"compile.txt")
    with (logdir/"compile.txt").open("a",encoding="utf8") as f: f.write("Java sources compiled successfully (exit code 0).\n")
    run(["java","-cp",BUILD,"anticafe.SimulationTest"],logdir/"java.txt")
    run([sys.executable,"analytics/generate_scenarios.py"])
    scenarios={"example":ROOT/"scenarios"/"example",**{l:ROOT/"scenarios"/"experiments"/l for l in ("low","medium","high")}}
    for name,path in scenarios.items():
        py=RESULTS/"python" if name=="example" else RESULTS/"experiments"/name/"python"
        jv=RESULTS/"java" if name=="example" else RESULTS/"experiments"/name/"java"
        run([sys.executable,"python/main.py",path,"--output",py])
        run(["java","-cp",BUILD,"anticafe.Main",path,jv])
        run([sys.executable,"scripts/compare_results.py",py,jv],logdir/(f"compare_{name}.txt"))
    run([sys.executable,"analytics/analyze.py"])
    run([sys.executable,"scripts/render_test_logs.py"])
if __name__=="__main__":main()
