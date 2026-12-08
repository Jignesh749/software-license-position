# software-license-position

Python toolkit for **Software Asset Management (SAM)**: reconcile discovered software installs against licence entitlements, produce a draft **Effective License Position (ELP)**, flag compliance shortfalls and upcoming renewals, and find unused licences to re-harvest.

All products, vendors, devices and contracts are **synthetic**.

## What it does

| Step | File | Detail |
|---|---|---|
| Inventory & contracts | `data.py` | Simulated device inventory, installs reported by two discovery tools (SCCM / BigFix style), entitlements with licence metric, unit cost and renewal date, per-user usage |
| Data quality | `elp.normalise` | Normalises product names to a catalogue, drops unknown titles, removes duplicate installs seen by both tools, logs every issue |
| Consumption | `elp.consumption` | Counts licences by metric: per device, per user (distinct users), per core (4-core minimum per server) |
| License position | `elp.license_position` | Entitled − consumed → SHORTFALL / surplus, compliance exposure at list price, days to renewal and a renewal flag |
| Harvest | `elp.unused_licences` | Per-user licences idle > 60 days and the annual cost that could be re-used |
| Report | `report.py` | `reports/license_position.csv`, `reports/harvest_candidates.csv`, `reports/report.md` (copy in `sample_report.md`) |

## Example result (default seed)

* 60 data-quality fixes before counting (name normalisation + cross-tool duplicates)
* 4 products in shortfall, ~$168K compliance exposure at list price
* ~$235K of per-user licences idle for 60+ days that could be re-harvested before buying more

## Run

```bash
pip install -r requirements.txt
python report.py
pytest -q     # 4 tests
```

## Notes

The same logic maps to a ServiceNow SAM Pro workflow: discovery data → normalisation → reconciliation → license position report → remediation / re-harvest tasks.
