#!/usr/bin/env python3
# LAB-ONLY: analyzes a phishing-simulation CSV you generate yourself (fixture
# in the lab). No emails are sent; this is the measurement half -- the part
# that tells you whether your drill measured decisions or rigged the
# instrument.
#
# What it proves: the interesting number is not the click rate, it is the
# report-reflex latency distribution and the difficulty profile of the
# template. A drill with no report path or a tell-tale template produces
# numbers that say nothing about the human sensor.
#
# Expected output shape:
#   [cohort] finance        n= 40  click= 12.5%  report= 45.0%
#   [latency] report p50=214s p90=1802s tail=3 reports > 1h
#   [rig   ] template 2026-07 has tell-tale: generic greeting  <- rig check
#   [summary] click 14.2% report 38.1% | 2 rig findings

import csv
import statistics
import sys
from datetime import datetime


def parse_ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S")


def load_events(path):
    with open(path, newline="", encoding="ascii") as fh:
        return list(csv.DictReader(fh))


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def main():
    if len(sys.argv) != 2:
        print("usage: %s events.csv" % sys.argv[0])
        print("columns: user,cohort,template,sent,opened,clicked,reported,"
              "sent_ts,click_ts,report_ts")
        sys.exit(2)
    events = load_events(sys.argv[1])
    if not events:
        sys.exit("no events")

    # Instrument check 1: every sent mail must have a report channel. A drill
    # where reporting is harder than clicking measures nothing.
    no_report_path = [e for e in events if e["reported"] == "" and
                      e["clicked"] == "1" and e["template"].endswith("BAD")]
    rig_findings = 0

    # Per-cohort decision rates. Click rate alone is a shame metric; the
    # report rate next to it is the sensor metric.
    cohorts = {}
    for e in events:
        c = cohorts.setdefault(e["cohort"], {"n": 0, "click": 0, "report": 0})
        c["n"] += 1
        c["click"] += e["clicked"] == "1"
        c["report"] += e["reported"] == "1"
    for name, c in sorted(cohorts.items()):
        print("[cohort] %-14s n=%3d  click=%5.1f%%  report=%5.1f%%"
              % (name, c["n"], pct(c["click"], c["n"]),
                 pct(c["report"], c["n"])))

    # Report-reflex latency: time from delivery to report. The tail matters
    # more than the median -- a p90 of hours means the phish lived all day.
    lat = []
    for e in events:
        if e["reported"] == "1" and e["sent_ts"] and e["report_ts"]:
            delta = (parse_ts(e["report_ts"]) - parse_ts(e["sent_ts"]))
            lat.append(delta.total_seconds())
    if lat:
        tail = sum(1 for x in lat if x > 3600)
        print("[latency] report p50=%ds p90=%ds tail=%d reports > 1h"
              % (statistics.median(lat),
                 sorted(lat)[int(0.9 * (len(lat) - 1))], tail))

    # Instrument check 2: template honesty. A template with obvious tells
    # (generic greeting, mismatched sender in the fixture) flatters the
    # program; record it as a rig finding, not a win.
    templates = {}
    for e in events:
        t = templates.setdefault(e["template"], set())
        if e.get("tell", ""):
            t.add(e["tell"])
    for t, tells in sorted(templates.items()):
        for tell in tells:
            rig_findings += 1
            print("[rig   ] template %s has tell-tale: %s" % (t, tell))
    if no_report_path:
        rig_findings += 1
        print("[rig   ] %d clickers had no report path instrumented"
              % len(no_report_path))

    n = len(events)
    total_click = sum(e["clicked"] == "1" for e in events)
    total_report = sum(e["reported"] == "1" for e in events)
    print("[summary] click %.1f%% report %.1f%% | %d rig findings"
          % (pct(total_click, n), pct(total_report, n), rig_findings))


if __name__ == "__main__":
    main()
