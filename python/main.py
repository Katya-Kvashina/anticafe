import argparse
from pathlib import Path
from allocation import STRATEGIES
from simulator import load_scenario, simulate, save_csv, VISIT_FIELDS, TIMELINE_FIELDS

def main():
    p = argparse.ArgumentParser(description="Anticafe simulation (Python)")
    p.add_argument("scenario", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    tables, requests = load_scenario(args.scenario)
    for strategy in STRATEGIES:
        visits, timeline = simulate(tables, requests, strategy)
        save_csv(args.output / f"{strategy}_visits.csv", VISIT_FIELDS, visits)
        save_csv(args.output / f"{strategy}_timeline.csv", TIMELINE_FIELDS, timeline)
        print(f"{strategy}: served={sum(v['status']=='paid' for v in visits)}/{len(visits)}, revenue_kop={timeline[-1]['revenue_kop']}")
if __name__ == "__main__":
    main()
