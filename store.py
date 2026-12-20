import json
import os

PATH = os.path.join(os.path.dirname(__file__), "plots.json")


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(plots):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(plots, f, ensure_ascii=False, indent=2)


def add(plot):
    plots = load()
    plots.append(plot)
    save(plots)


def search(max_price=None, size_marla=None, block=None):
    out = []
    for p in load():
        if max_price and p["price"] > max_price:
            continue
        if size_marla and p["size_marla"] != size_marla:
            continue
        if block and block.lower() not in p["block"].lower():
            continue
        out.append(p)
    return out


def get(plot_id):
    return next((p for p in load() if p["id"].lower() == plot_id.lower()), None)
