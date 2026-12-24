"""Whole-game results for the exact subset of Los Tres who logged minutes."""
from __future__ import annotations

from collections import defaultdict

GUARDS = ("Dylan Harper", "Stephon Castle", "De'Aaron Fox")
KEYS = dict(zip("HCF", GUARDS))
COUNTS = ("pts", "ast", "reb", "tov", "fta", "fgm", "fga", "fg3m", "fg3a")


def splits(games, logs):
    result = defaultdict(list)
    if games.empty or logs.empty:
        return result
    played = logs[logs.player_name.isin(GUARDS) & (logs["min"] > 0)]
    boxes = {gid: group.set_index("player_name") for gid, group in played.groupby("game_id")}
    for game in games[games.status == "Final"].sort_values("game_date").to_dict("records"):
        box = boxes.get(game["game_id"])
        if box is None:
            continue
        active = "".join(k for k, name in KEYS.items() if name in box.index)
        totals = {stat: int(box[stat].sum()) for stat in COUNTS}
        result[active].append(dict(game=game, players=box.to_dict("index"), **totals))
    return result


def averages(rows, name=None):
    selected = [r["players"][name] for r in rows] if name else rows
    total = {stat: sum(p[stat] for p in selected) for stat in COUNTS}
    values = {s: total[s] / len(selected) for s in COUNTS}
    made = total["fgm"] - total["fg3m"]
    attempts = total["fga"] - total["fg3a"]
    values["two"] = f"{100*made/attempts:.1f}%" if attempts else "—"
    denom = 2 * (total["fga"] + 0.44 * total["fta"])
    values["ts"] = f'{100*total["pts"]/denom:.1f}%' if denom else "—"
    return values
