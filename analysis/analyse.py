"""Compare the two honeypot regions and reproduce the report's statistics and charts.

Usage:
    python analyse.py daily_US.csv ips_US.json daily_EU.csv ips_EU.json

The input files come from queries/tpot_queries.js (run once on each sensor):
    daily_<host>.csv   - per-day Cowrie events and unique source IPs
    ips_<host>.json    - events per source IP, per honeypot

Outputs the daily comparison (Mann-Whitney U), the attacker overlap between the
two regions (Jaccard), and two figures:
    exhibit1_volume_vs_ips.png   - events per day vs unique IPs per day
    exhibit2_concentration.png   - how concentrated the traffic is (log-log CCDF)

Needs: pip install numpy scipy matplotlib
"""
import csv
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
from scipy.stats import mannwhitneyu, wilcoxon

US_COLOR, EU_COLOR = "#2a78d6", "#eb6834"   # US blue, Europe orange (used throughout the report)


def load_daily(path):
    with open(path, newline="") as f:
        return [{k: (v if k == "date" else int(v)) for k, v in row.items()}
                for row in csv.DictReader(f)]


def col(rows, name):
    return [r[name] for r in rows]


def compare(label, us, eu):
    u, p = mannwhitneyu(us, eu, alternative="two-sided")
    try:
        pw = wilcoxon(us, eu).pvalue
    except ValueError:
        pw = float("nan")
    print(f"{label:<34} US median {np.median(us):>9,.0f}  EU median {np.median(eu):>9,.0f}"
          f"  Mann-Whitney U={u:.0f} p={p:.3f}  paired Wilcoxon p={pw:.3f}")


def main(us_daily_f, us_ips_f, eu_daily_f, eu_ips_f):
    us, eu = load_daily(us_daily_f), load_daily(eu_daily_f)
    assert col(us, "date") == col(eu, "date"), "The two files must cover the same days"

    print("\n== Daily Cowrie comparison (14 days, UTC) ==")
    compare("Events", col(us, "events"), col(eu, "events"))
    compare("Events without big network", col(us, "events_without_big"), col(eu, "events_without_big"))
    compare("Unique IPs", col(us, "unique_ips"), col(eu, "unique_ips"))
    compare("Unique IPs without big network", col(us, "unique_ips_without_big"), col(eu, "unique_ips_without_big"))
    print("Totals  events: US {:,} EU {:,}  |  without big network: US {:,} EU {:,}".format(
        sum(col(us, "events")), sum(col(eu, "events")),
        sum(col(us, "events_without_big")), sum(col(eu, "events_without_big"))))

    with open(us_ips_f) as f: us_ips = json.load(f)
    with open(eu_ips_f) as f: eu_ips = json.load(f)

    print("\n== Do the same attackers hit both regions? ==")
    for hp in ("Cowrie", "Dionaea"):
        a, b = {ip for ip, _ in us_ips[hp]}, {ip for ip, _ in eu_ips[hp]}
        both = a & b
        print(f"{hp:<8} US {len(a):,} IPs, EU {len(b):,} IPs, in both {len(both):,}"
              f"  Jaccard={len(both) / len(a | b):.3f}"
              f"  overlap coefficient={len(both) / min(len(a), len(b)):.3f}")
        for name, data in (("US", us_ips[hp]), ("EU", eu_ips[hp])):
            tot = sum(c for _, c in data)
            shared = sum(c for ip, c in data if ip in both)
            print(f"         {name}: {100 * shared / tot:.1f}% of events come from IPs seen in both regions")

    # Figure 1: same volume, different attackers
    days = [d[5:] for d in col(us, "date")]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4), constrained_layout=True)
    for ax, key, title in ((ax1, "events", "Cowrie events per day"),
                           (ax2, "unique_ips", "Unique source IPs per day")):
        ax.plot(days, col(us, key), color=US_COLOR, lw=2, marker="o", ms=4, label="US (us-central1)")
        ax.plot(days, col(eu, key), color=EU_COLOR, lw=2, marker="o", ms=4, label="Europe (europe-west1)")
        ax.set_title(title, loc="left", fontsize=11)
        ax.set_xlabel("October 2026 (UTC)")
        ax.tick_params(axis="x", rotation=60)
        ax.grid(axis="y", alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)
    ax1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax1.legend(frameon=False)
    fig.savefig("exhibit1_volume_vs_ips.png", dpi=200)

    # Figure 2: how concentrated is the traffic (events per IP, log-log)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), constrained_layout=True)
    for ax, hp in zip(axes, ("Cowrie", "Dionaea")):
        for name, data, colr in (("US", us_ips[hp], US_COLOR), ("Europe", eu_ips[hp], EU_COLOR)):
            c = np.sort(np.array([x for _, x in data]))
            ccdf = 1.0 - np.arange(len(c)) / len(c)
            ax.loglog(c, ccdf, color=colr, lw=2, label=name)
        ax.set_title(f"{hp}: share of IPs sending at least N events", loc="left", fontsize=11)
        ax.set_xlabel("Events from one IP")
        ax.set_ylabel("Share of IPs")
        ax.grid(alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False)
    fig.savefig("exhibit2_concentration.png", dpi=200)
    print("\nSaved exhibit1_volume_vs_ips.png and exhibit2_concentration.png")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
