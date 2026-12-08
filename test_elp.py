import pandas as pd

from elp import normalise, consumption, license_position, unused_licences


def _fixture():
    devices = pd.DataFrame({"device_id": ["D1", "D2", "D3"], "user_id": ["a", "a", "b"], "cores": [2, 8, 4]})
    installs = pd.DataFrame({"device_id": ["D1", "D2", "D3", "D1", "D3"],
                             "user_id": ["a", "a", "b", "a", "b"],
                             "product": ["Tool", "Tool", "Tool", "TOOL ", "DB"],
                             "vendor": "V", "source": ["SCCM", "SCCM", "SCCM", "BigFix", "SCCM"]})
    ents = pd.DataFrame({"product": ["Tool", "DB"], "vendor": "V", "metric": ["per_user", "per_core"],
                         "quantity": [1, 8], "unit_cost": [100, 1000],
                         "renewal_date": pd.to_datetime(["2027-01-01", "2028-01-01"])})
    return devices, installs, ents


def test_normalise_fixes_names_and_dedupes():
    _, inst, _ = _fixture()
    clean, issues = normalise(inst, ["Tool", "DB"])
    assert len(clean) == 4
    assert set(issues["issue"]) >= {"product name normalised", "duplicate install across discovery tools"}


def test_consumption_metrics():
    dev, inst, ents = _fixture()
    clean, _ = normalise(inst, ["Tool", "DB"])
    c = consumption(clean, dev, ents)
    assert c["Tool"] == 2          # two distinct users
    assert c["DB"] == 4            # 4 cores (minimum 4)


def test_license_position_flags_shortfall_and_renewal():
    dev, inst, ents = _fixture()
    clean, _ = normalise(inst, ["Tool", "DB"])
    elp = license_position(clean, dev, ents, today="2026-12-07")
    tool = elp.set_index("product").loc["Tool"]
    assert tool.status == "SHORTFALL" and tool.exposure_cost == 100
    assert bool(tool.renewal_flag)
    assert elp.set_index("product").loc["DB"].status == "surplus"


def test_unused_licences_savings():
    ents = pd.DataFrame({"product": ["Tool"], "unit_cost": [100]})
    usage = pd.DataFrame({"user_id": ["a", "b", "c"], "product": "Tool", "days_since_use": [5, 90, 200]})
    idle = unused_licences(usage, ents, idle_days=60)
    assert idle.loc[0, "idle_users"] == 2 and idle.loc[0, "potential_savings"] == 200
