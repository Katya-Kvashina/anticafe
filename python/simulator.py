"""Процедурная модель: минуты, копейки, одна компания за столом."""
import csv
import heapq
from pathlib import Path
from allocation import select_table

VISIT_FIELDS = ["id", "arrival", "size", "duration", "tariff", "status",
                "table_id", "start", "end", "amount_kop"]
TIMELINE_FIELDS = ["minute", "occupied_tables", "reserved_seats", "occupied_seats", "revenue_kop"]

def price(minutes, size, tariff):
    if minutes < 0 or size <= 0:
        raise ValueError("Invalid visit")
    if tariff == "standard":
        return minutes * 300 * size
    if tariff == "capped":
        return min(minutes * 400, 60000) * size
    raise ValueError("Unknown tariff")

def open_visit(visits, occupied, tables, request, strategy):
    table = select_table(tables, occupied, request["size"], strategy)
    if request["id"] in visits:
        raise ValueError("Duplicate visit")
    visit = dict(request, status="rejected", table_id="", start="", end="", amount_kop=0)
    if table is not None:
        visit.update(status="active", table_id=table, start=request["arrival"])
        occupied[table] = request["id"]
    visits[request["id"]] = visit
    return visit

def finish_visit(visit, minute):
    if visit["status"] != "active" or minute < visit["start"]:
        raise ValueError("Invalid end or state")
    visit.update(status="awaiting_payment", end=minute,
                 amount_kop=price(minute - visit["start"], visit["size"], visit["tariff"]))

def pay_visit(visit, occupied, success):
    if visit["status"] != "awaiting_payment" or occupied.get(visit["table_id"]) != visit["id"]:
        raise ValueError("Invalid payment state")
    if not success:
        return 0
    visit["status"] = "paid"
    del occupied[visit["table_id"]]
    return visit["amount_kop"]

def make_snapshot(minute, tables, occupied, visits, revenue):
    return dict(minute=minute, occupied_tables=len(occupied),
                reserved_seats=sum(tables[t] for t in occupied),
                occupied_seats=sum(visits[i]["size"] for i in occupied.values()),
                revenue_kop=revenue)

def load_scenario(path):
    path = Path(path)
    with (path / "tables.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    tables = {int(r["id"]): int(r["capacity"]) for r in rows}
    if not tables or len(tables) != len(rows) or any(i <= 0 or c <= 0 for i, c in tables.items()):
        raise ValueError("Invalid tables")
    with (path / "requests.csv").open(newline="", encoding="utf-8") as f:
        requests = [dict(id=int(r["id"]), arrival=int(r["arrival"]), size=int(r["size"]),
                         duration=int(r["duration"]), tariff=r["tariff"]) for r in csv.DictReader(f)]
    if len({r["id"] for r in requests}) != len(requests) or any(
        r["id"] <= 0 or r["arrival"] < 0 or r["size"] <= 0 or r["duration"] <= 0
        or r["tariff"] not in ("standard", "capped") for r in requests
    ):
        raise ValueError("Invalid request")
    return dict(sorted(tables.items())), sorted(requests, key=lambda r: (r["arrival"], r["id"]))

def simulate(tables, requests, strategy):
    occupied, visits = {}, {}
    queue = []  # (minute, visit_id); уходы раньше входов того же времени
    revenue = 0
    timeline = [make_snapshot(0, tables, occupied, visits, revenue)]
    def record(minute):
        snapshot = make_snapshot(minute, tables, occupied, visits, revenue)
        if timeline[-1]["minute"] == minute:
            timeline[-1] = snapshot
        else:
            timeline.append(snapshot)
    def depart_until(limit=None):
        nonlocal revenue
        while queue and (limit is None or queue[0][0] <= limit):
            minute, visit_id = heapq.heappop(queue)
            visit = visits[visit_id]
            finish_visit(visit, minute)
            revenue += pay_visit(visit, occupied, True)
            record(minute)
    for request in sorted(requests, key=lambda r: (r["arrival"], r["id"])):
        depart_until(request["arrival"])
        visit = open_visit(visits, occupied, tables, request, strategy)
        if visit["status"] == "active":
            heapq.heappush(queue, (request["arrival"] + request["duration"], request["id"]))
        record(request["arrival"])
    depart_until()
    return [visits[i] for i in sorted(visits)], timeline

def save_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
