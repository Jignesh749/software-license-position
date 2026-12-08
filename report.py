"""Build the draft license position report (markdown + CSV)."""
from pathlib import Path

from data import make_data, PRODUCTS
from elp import normalise, license_position, unused_licences


def main(out="reports"):
    Path(out).mkdir(exist_ok=True)
    devices, installs, ents, usage = make_data()
    clean, issues = normalise(installs, [p[0] for p in PRODUCTS])
    elp = license_position(clean, devices, ents)
    idle = unused_licences(usage, ents)
    elp.to_csv(f"{out}/license_position.csv", index=False)
    idle.to_csv(f"{out}/harvest_candidates.csv", index=False)
    cols = ["product", "vendor", "metric", "quantity", "consumed", "position", "status", "exposure_cost", "days_to_renewal"]
    md = ["# Draft Effective License Position", "",
          "## Data quality", "", issues.to_markdown(index=False), "",
          "## License position", "", elp[cols].to_markdown(index=False), "",
          f"Compliance exposure (shortfalls x list price): **${elp.exposure_cost.sum():,.0f}**  ",
          f"Renewals in next 120 days: **{int(elp.renewal_flag.sum())}**", "",
          "## Harvest candidates (per-user licences idle > 60 days)", "", idle.to_markdown(index=False), "",
          f"Potential annual savings from re-harvesting: **${idle.potential_savings.sum():,.0f}**"]
    Path(f"{out}/report.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
