"""Synthetic software asset data: installs (from discovery tools), entitlements (contracts) and usage.
All products, vendors and numbers are simulated."""
import numpy as np
import pandas as pd

PRODUCTS = [
    # product, vendor, metric, unit_cost
    ("Office Suite Pro", "VendorA", "per_device", 420),
    ("Visio Plan", "VendorA", "per_user", 180),
    ("DB Server Enterprise", "VendorA", "per_core", 7200),
    ("PDF Editor", "VendorB", "per_user", 240),
    ("Design Studio", "VendorB", "per_user", 660),
    ("Stats Package", "VendorC", "per_user", 1900),
    ("Remote Desktop Tool", "VendorD", "per_device", 95),
    ("Project Planner", "VendorA", "per_user", 360),
]


def make_data(seed: int = 3, n_devices: int = 2500):
    rng = np.random.default_rng(seed)
    users = [f"u{i:05d}" for i in range(int(n_devices * 0.9))]
    devices = pd.DataFrame({"device_id": [f"D{i:05d}" for i in range(n_devices)],
                            "user_id": rng.choice(users, n_devices),
                            "cores": rng.choice([2, 4, 8, 16], n_devices, p=[.1, .5, .3, .1]),
                            "is_server": rng.random(n_devices) < 0.06,
                            "last_seen_days": rng.integers(0, 120, n_devices)})
    rows, ents, use = [], [], []
    for p, v, metric, cost in PRODUCTS:
        share = {"Office Suite Pro": .92, "DB Server Enterprise": .0, "Remote Desktop Tool": .35}.get(p, rng.uniform(.03, .2))
        pool = devices[devices.is_server] if p.startswith("DB") else devices
        sel = pool.sample(frac=share if share else .5, random_state=int(rng.integers(1e6)))
        for _, d in sel.iterrows():
            rows.append({"device_id": d.device_id, "user_id": d.user_id, "product": p, "vendor": v,
                         "version": rng.choice(["2021", "2024"], p=[.3, .7]),
                         "source": rng.choice(["SCCM", "BigFix"], p=[.7, .3])})
        inst = pd.DataFrame(rows)
        n_need = {"per_device": len(sel), "per_user": sel.user_id.nunique(),
                  "per_core": int(np.maximum(sel.cores, 4).sum())}[metric]
        owned = int(n_need * rng.uniform(.85, 1.25))
        ents.append({"product": p, "vendor": v, "metric": metric, "quantity": owned, "unit_cost": cost,
                     "contract_id": f"C-{v[-1]}{rng.integers(100, 999)}",
                     "renewal_date": pd.Timestamp("2026-12-07") + pd.Timedelta(days=int(rng.integers(10, 400)))})
        if metric == "per_user":
            for uid in sel.user_id.unique():
                use.append({"user_id": uid, "product": p, "days_since_use": int(rng.exponential(35))})
    installs = pd.DataFrame(rows).drop_duplicates(["device_id", "product"])
    # inject data-quality issues: duplicate across tools, blank product names
    dup = installs.sample(40, random_state=1).assign(source="BigFix")
    bad = installs.sample(10, random_state=2).assign(product=lambda d: d["product"].str.upper() + " ")
    installs = pd.concat([installs, dup, bad], ignore_index=True)
    return devices, installs, pd.DataFrame(ents), pd.DataFrame(use)
