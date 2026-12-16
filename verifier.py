#!/usr/bin/env python3
"""
Sovereign compute verifier - prototype (one test).

Checks whether a service endpoint could physically be where its provider says,
using the speed-of-light limit on network round-trip times measured from
probes around the world (Globalping network, free, no account needed).

Logic
-----
Light in fibre covers about 200 km per millisecond one way, so a round trip
of R ms means the server is at most ~100 * R km from the probe.
If the claimed location is farther than that from ANY probe, the claim is
physically impossible for the server that answered (the "front door").

This tests the endpoint that answers on the network, not necessarily the GPU
behind it. CDNs/anycast can answer from a nearby edge; the script flags this.

Usage
-----
  python3 verifier.py                         # calibration: AWS Cape Town region
  python3 verifier.py --target api.example.com --claim nairobi
  python3 verifier.py --target api.example.com --lat -1.29 --lon 36.82 --claim-name "Nairobi DC"

Only the Python standard library is used.
"""

import argparse
import json
import math
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

API = "https://api.globalping.io/v1/measurements"
KM_PER_MS_RTT = 100.0  # ~200 km/ms one-way in fibre -> 100 km per ms of round trip

# Reference locations: used for named claims and as candidate "where could it be" sites.
CITIES = {
    "nairobi": (-1.286, 36.817), "mombasa": (-4.043, 39.668),
    "dar es salaam": (-6.792, 39.208), "kampala": (0.347, 32.582),
    "kigali": (-1.944, 30.062), "addis ababa": (9.030, 38.740),
    "lagos": (6.524, 3.379), "abuja": (9.076, 7.398), "accra": (5.603, -0.187),
    "dakar": (14.716, -17.467), "abidjan": (5.360, -4.008),
    "johannesburg": (-26.204, 28.047), "cape town": (-33.925, 18.424),
    "cairo": (30.044, 31.236), "casablanca": (33.573, -7.590),
    "tunis": (36.806, 10.181), "luanda": (-8.839, 13.289),
    "london": (51.507, -0.128), "frankfurt": (50.110, 8.682),
    "amsterdam": (52.370, 4.895), "paris": (48.857, 2.352),
    "marseille": (43.296, 5.370), "lisbon": (38.722, -9.139),
    "ashburn": (39.044, -77.488), "mumbai": (19.076, 72.878),
    "dubai": (25.205, 55.271), "singapore": (1.352, 103.820),
}

DEFAULT_COUNTRIES = ["ZA", "KE", "NG", "TZ", "EG", "GH", "RW", "UG", "MA",
                     "GB", "DE", "NL", "FR", "US", "IN", "AE"]


def haversine_km(a, b):
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    d = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(d))


def http_json(url, body=None, token=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json",
               "User-Agent": "sovereign-verifier-prototype/0.1"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code}: {e.read().decode()[:500]}")


def run_measurement(target, countries, per_country, protocol, port, packets, token):
    body = {
        "type": "ping",
        "target": target,
        "locations": [{"country": c, "limit": per_country} for c in countries],
        "measurementOptions": {"packets": packets, "protocol": protocol},
    }
    if protocol == "TCP":
        body["measurementOptions"]["port"] = port
    created = http_json(API, body, token)
    mid = created["id"]
    print(f"Measurement {mid} started on {created.get('probesCount', '?')} probes...")
    for _ in range(120):
        time.sleep(1)
        m = http_json(f"{API}/{mid}", token=token)
        if m.get("status") != "in-progress":
            return m
    sys.exit("Timed out waiting for results.")


def analyse(measurement, claim_name, claim_ll):
    rows = []
    for r in measurement.get("results", []):
        p, res = r.get("probe", {}), r.get("result", {})
        stats = res.get("stats") or {}
        mn = stats.get("min")
        if mn is None or p.get("latitude") is None:
            continue
        loc = (p["latitude"], p["longitude"])
        max_km = mn * KM_PER_MS_RTT
        dist_claim = haversine_km(loc, claim_ll)
        rows.append({
            "probe": f"{p.get('city')}, {p.get('country')}",
            "network": p.get("network"), "asn": p.get("asn"),
            "lat": loc[0], "lon": loc[1],
            "min_rtt_ms": round(mn, 2),
            "max_distance_km": round(max_km),
            "distance_to_claim_km": round(dist_claim),
            "consistent": dist_claim <= max_km,
            "resolved": res.get("resolvedAddress"),
        })
    if not rows:
        sys.exit("No usable probe results (target may block this protocol/port).")

    violations = [r for r in rows if not r["consistent"]]
    resolved = sorted({r["resolved"] for r in rows if r["resolved"]})

    # Which reference cities are consistent with every probe?
    feasible = []
    for name, ll in CITIES.items():
        if all(haversine_km((r["lat"], r["lon"]), ll) <= r["max_distance_km"] for r in rows):
            feasible.append(name.title())

    # Tightest bound near the claim: how precisely do nearby probes pin it down?
    tight = min(rows, key=lambda r: r["max_distance_km"])
    if violations:
        verdict = "INCONSISTENT"
        why = (f"{len(violations)} probe(s) got replies faster than light could travel "
               f"to and from {claim_name}.")
    elif tight["max_distance_km"] <= 1500 and tight["distance_to_claim_km"] <= tight["max_distance_km"]:
        verdict = "CONSISTENT (strong)"
        why = (f"A probe in {tight['probe']} bounds the server within ~{tight['max_distance_km']} km, "
               f"and {claim_name} is inside that area.")
    else:
        verdict = "CONSISTENT (weak)"
        why = "No probe close enough to pin the location tightly; claim is possible but not confirmed."

    return {"rows": sorted(rows, key=lambda r: r["min_rtt_ms"]), "violations": violations,
            "resolved": resolved, "feasible": feasible, "verdict": verdict, "why": why}


def report(target, claim_name, claim_ll, protocol, port, mid, a):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    out = [
        f"# Sovereignty check: `{target}`", "",
        f"- **Claimed location:** {claim_name} ({claim_ll[0]:.3f}, {claim_ll[1]:.3f})",
        f"- **Test:** {protocol} ping" + (f" to port {port}" if protocol == "TCP" else "")
        + f", Globalping measurement `{mid}`, {now}",
        f"- **Verdict:** **{a['verdict']}**. {a['why']}",
        f"- **Reference sites consistent with all probes:** "
        + (", ".join(a["feasible"]) if a["feasible"] else "none of the reference list"),
    ]
    if len(a["resolved"]) > 1:
        out.append(f"- **Note:** probes resolved {len(a['resolved'])} different addresses "
                   f"({', '.join(a['resolved'][:5])}). Likely a CDN or anycast front door; "
                   "the result describes the nearest edge, not necessarily the compute.")
    out += ["", "| Probe | Network | Min RTT (ms) | Server within (km) | Claim distance (km) | OK |",
            "| --- | --- | --- | --- | --- | --- |"]
    for r in a["rows"]:
        out.append(f"| {r['probe']} | {r['network']} | {r['min_rtt_ms']} | {r['max_distance_km']} "
                   f"| {r['distance_to_claim_km']} | {'yes' if r['consistent'] else '**no**'} |")
    out += ["", "## Method and limits", "",
            "- Round-trip time sets an upper bound on distance: ~100 km per ms (light in fibre, "
            "real routes are slower, so true bounds are tighter than shown - the test is conservative).",
            "- It locates the server that answers the connection. A CDN, proxy or gateway can answer "
            "from one place while the model runs elsewhere.",
            "- Probe coverage in some African countries is thin, which weakens confirmation there.",
            "- This is a prototype: one measurement, one point in time."]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Speed-of-light check of a claimed server location.")
    ap.add_argument("--target", default="ec2.af-south-1.amazonaws.com",
                    help="Hostname or IP to test (default: AWS Cape Town region, a calibration test)")
    ap.add_argument("--claim", default="cape town", help="Claimed city from the built-in list")
    ap.add_argument("--lat", type=float, help="Claimed latitude (overrides --claim)")
    ap.add_argument("--lon", type=float, help="Claimed longitude (overrides --claim)")
    ap.add_argument("--claim-name", help="Label for a lat/lon claim")
    ap.add_argument("--protocol", default="TCP", choices=["TCP", "ICMP"],
                    help="TCP works on most web/API endpoints; ICMP is often blocked")
    ap.add_argument("--port", type=int, default=443)
    ap.add_argument("--countries", default=",".join(DEFAULT_COUNTRIES))
    ap.add_argument("--per-country", type=int, default=2)
    ap.add_argument("--packets", type=int, default=5)
    ap.add_argument("--token", help="Optional Globalping token (higher limits)")
    ap.add_argument("--out", default="report.md")
    args = ap.parse_args()

    if args.lat is not None and args.lon is not None:
        claim_ll, claim_name = (args.lat, args.lon), args.claim_name or f"{args.lat},{args.lon}"
    else:
        key = args.claim.lower()
        if key not in CITIES:
            sys.exit(f"Unknown city '{args.claim}'. Use --lat/--lon or one of: {', '.join(CITIES)}")
        claim_ll, claim_name = CITIES[key], args.claim.title()

    countries = [c.strip().upper() for c in args.countries.split(",") if c.strip()]
    m = run_measurement(args.target, countries, args.per_country, args.protocol,
                        args.port, args.packets, args.token)
    a = analyse(m, claim_name, claim_ll)
    md = report(args.target, claim_name, claim_ll, args.protocol, args.port, m.get("id"), a)
    with open(args.out, "w") as f:
        f.write(md)
    with open(args.out.rsplit(".", 1)[0] + ".json", "w") as f:
        json.dump({"measurement": m, "analysis": a}, f, indent=2)
    print(md)
    print(f"\nSaved {args.out} and raw data.")


if __name__ == "__main__":
    main()
