"""Effective License Position (ELP): normalise installs, reconcile against entitlements,
flag shortfalls/surplus, unused licences and upcoming renewals."""
import numpy as np
import pandas as pd


def normalise(installs: pd.DataFrame, catalogue: list) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Clean product names against the catalogue and de-duplicate records seen by two discovery tools.
    Returns (clean installs, data-quality issues)."""
    canon = {c.lower(): c for c in catalogue}
    df = installs.copy()
    df["product_raw"] = df["product"]
    df["product"] = df["product"].str.strip().str.lower().map(canon)
    issues = []
    renamed = df[df["product"].notna() & (df["product"] != df["product_raw"])]
    if len(renamed):
        issues.append({"issue": "product name normalised", "rows": len(renamed)})
    unknown = df[df["product"].isna()]
    if len(unknown):
        issues.append({"issue": "unknown product (not in catalogue)", "rows": len(unknown)})
    df = df.dropna(subset=["product"])
    before = len(df)
    df = df.drop_duplicates(["device_id", "product"])
    if before - len(df):
        issues.append({"issue": "duplicate install across discovery tools", "rows": before - len(df)})
    return df.drop(columns="product_raw"), pd.DataFrame(issues)


def consumption(installs: pd.DataFrame, devices: pd.DataFrame, entitlements: pd.DataFrame) -> pd.Series:
    """Licences consumed per product according to its licence metric (minimum 4 cores per server)."""
    m = installs.merge(devices[["device_id", "cores"]], on="device_id", how="left")
    out = {}
    for _, e in entitlements.iterrows():
        sub = m[m["product"] == e["product"]]
        if e["metric"] == "per_device":
            out[e["product"]] = len(sub)
        elif e["metric"] == "per_user":
            out[e["product"]] = sub["user_id"].nunique()
        elif e["metric"] == "per_core":
            out[e["product"]] = int(np.maximum(sub["cores"].fillna(4), 4).sum())
    return pd.Series(out, name="consumed")


def license_position(installs, devices, entitlements, today="2026-12-07", renewal_window_days=120):
    cons = consumption(installs, devices, entitlements)
    elp = entitlements.set_index("product").join(cons).reset_index()
    elp["consumed"] = elp["consumed"].fillna(0).astype(int)
    elp["position"] = elp["quantity"] - elp["consumed"]
    elp["status"] = np.where(elp["position"] < 0, "SHORTFALL", np.where(elp["position"] > 0, "surplus", "balanced"))
    elp["exposure_cost"] = np.where(elp["position"] < 0, -elp["position"] * elp["unit_cost"], 0)
    elp["surplus_value"] = np.where(elp["position"] > 0, elp["position"] * elp["unit_cost"], 0)
    days = (pd.to_datetime(elp["renewal_date"]) - pd.Timestamp(today)).dt.days
    elp["days_to_renewal"] = days
    elp["renewal_flag"] = days <= renewal_window_days
    return elp.sort_values(["status", "exposure_cost"], ascending=[True, False]).reset_index(drop=True)


def unused_licences(usage: pd.DataFrame, entitlements: pd.DataFrame, idle_days: int = 60) -> pd.DataFrame:
    """Per-user licences not used in `idle_days` -> harvest candidates with annual savings."""
    u = usage.merge(entitlements[["product", "unit_cost"]], on="product")
    idle = u[u["days_since_use"] > idle_days]
    return (idle.groupby("product").agg(idle_users=("user_id", "nunique"), unit_cost=("unit_cost", "first"))
            .assign(potential_savings=lambda d: d.idle_users * d.unit_cost)
            .sort_values("potential_savings", ascending=False).reset_index())
