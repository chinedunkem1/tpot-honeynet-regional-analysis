# Regional Differences in Attacker Activity Against Cloud Honeypots

A two-region T-Pot honeynet study: the **same** honeypot platform deployed in two Google Cloud
regions for two weeks, to test whether **location changes who attacks** — and whether any
difference is larger than chance would explain.

**Module:** Network Security (MACSH6011) · **Platform:** [T-Pot](https://github.com/telekom-security/tpotce) 24.04.1

---

## The question

> Does attacker activity against the same two honeypot services differ between a US and a European
> cloud region — and are the differences larger than chance would explain?

Running one platform in two regions of one provider holds everything constant except location:
if attack traffic is mostly internet-wide scanning the two sensors should look alike; if attackers
pick targets by region, they should not.

## Setup

| | US sensor | Europe sensor |
|---|---|---|
| Region | `us-central1` (Iowa) | `europe-west1` (Belgium) |
| Machine | e2-standard-4 | e2-standard-4 |
| Platform | T-Pot 24.04.1 | T-Pot 24.04.1 |
| Exposure | TCP/UDP ports 1–64000 open | TCP/UDP ports 1–64000 open |

Both ran the identical configuration over the **14 days from 1–14 October 2026 (UTC)**. The analysis
focuses on two honeypots: **Cowrie** (emulated SSH/Telnet) and **Dionaea** (emulated SMB, Microsoft
SQL Server and other services).

## Key findings

- **Same volume, twice the attackers.** Traffic volume was statistically indistinguishable between
  regions (Mann-Whitney U, *p* = 0.37 for Cowrie). But the US drew roughly **twice as many distinct
  attackers per day** — its quietest day (408 unique IPs) beat Europe's busiest (270) — a difference
  far beyond chance (*p* < 0.001).
- **Different targeted services.** On Dionaea the US was hit mostly on **SMB** (38%) and Europe mostly
  on **SQL Server** (48%); chi-square *p* < 0.001, Cramér's V = 0.32.
- **One campaign hid the volume gap.** A single network (Banatsync Srl) sent ~equal traffic to both
  sensors (174,790 vs 160,032 events). It had a **label change** mid-collection that a naïve
  by-name filter misses, and its Bulgarian registration made "Bulgaria" a top country — an artifact
  of one network's address registration, not a national pattern. Removing the campaign leaves the US
  with ~75% more traffic, matching the attacker gap.
- **Identical behaviour once inside.** Same credentials, same post-login commands (IoT BusyBox checks,
  Cisco/MikroTik probing), and one **identical planted SSH key** on both sensors. Location changed
  *who* attacked and *which* service — not the method.
- **A full Mirai chain and a real exploit.** An attacker served its own loader (`kla.sh`, listed on
  URLhaus as Mirai, 13 processor-specific builds); and Suricata caught a genuine **CVE-2023-46604**
  (Apache ActiveMQ, CVSS 9.8) exploit attempt on both sensors.
- **The practical lesson:** a honeynet's output is real threat intelligence — attacker IPs,
  credentials, live malware URLs, exploit attempts — but only once its labels are **verified**, not
  quoted. Geolocation and network tags misled the analysis more than once.

## Repository structure

```
report/     Full academic report (PDF) with all figures and references
queries/    tpot_queries.js — the Elasticsearch queries used to pull the data from each sensor
analysis/   analyse.py — regional comparison (Mann-Whitney, Jaccard overlap) and chart generation
data/        Kibana Lens exports behind the findings (top source IPs, commands, malware hashes)
docs/        related-work.md — how this design sits against the published literature
```

## How the analysis works

1. **Collect** — `queries/tpot_queries.js` is pasted into the T-Pot/Kibana browser console on each
   sensor. It queries Elasticsearch for per-day Cowrie events and unique source IPs, per-IP
   concentration, and the Dionaea port breakdown, then downloads `daily_<host>.csv` and
   `ips_<host>.json`.
2. **Compare** — `analysis/analyse.py` takes those files for both sensors and runs the statistical
   tests (Mann-Whitney U on daily counts, Jaccard overlap of attacker IPs) and produces the
   volume-vs-attackers and concentration figures.

```bash
pip install numpy scipy matplotlib
python analysis/analyse.py daily_US.csv ips_US.json daily_EU.csv ips_EU.json
```

The `data/` folder holds the aggregated Lens exports (the evidence behind the figures); the full
per-sensor raw exports are not included.

## Tools

T-Pot 24.04.1 (Cowrie, Dionaea, Suricata, Elastic Stack) · Google Compute Engine · Kibana (Discover,
Lens) · Python (NumPy, SciPy, Matplotlib) · threat-intel sources: URLhaus, MalwareBazaar, NVD, CISA KEV.

## Note

The honeypots are decoys — Cowrie and Dionaea only *emulate* services, so nothing was ever executed
on a real system, and the admin interfaces were restricted to a single analyst IP. All attacker IP
addresses shown are from unsolicited hostile traffic against the decoys.
