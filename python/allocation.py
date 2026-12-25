"""Стратегии подбора свободного стола. Таблицы хранятся в словаре id -> вместимость."""
STRATEGIES = ("first", "best", "worst")

def select_table(tables, occupied, size, strategy):
    if size <= 0 or strategy not in STRATEGIES:
        raise ValueError("Invalid group size or strategy")
    chosen = None
    for table_id, capacity in tables.items():
        if table_id in occupied or capacity < size:
            continue
        if strategy == "first":
            return table_id
        if chosen is None or (strategy == "best" and capacity < tables[chosen]) or (
            strategy == "worst" and capacity > tables[chosen]
        ):
            chosen = table_id
    return chosen
