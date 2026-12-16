# Sovereign compute verifier (prototype)

Tests whether an AI or cloud endpoint could physically be where its provider says it is.

Light in fibre travels about 200 km per millisecond. So if a probe gets a reply in R ms, the server must be within about 100 x R km of that probe. The tool measures round-trip times from probes across Africa, Europe, the US, India and the Gulf (via the free [Globalping](https://globalping.io) network) and checks the claimed location against every one of those limits.

## Run it

Needs Python 3.8+ and no installs.

```bash
# 1. Calibration: AWS's Cape Town region, a known location
python3 verifier.py

# 2. Test a claim
python3 verifier.py --target api.example.com --claim nairobi
python3 verifier.py --target api.example.com --lat -1.29 --lon 36.82 --claim-name "Nairobi DC"
```

Each run writes `report.md` (readable findings) and `report.json` (raw data).

## Reading the verdict

| Verdict | Meaning |
| --- | --- |
| CONSISTENT (strong) | A nearby probe pins the server within ~1,500 km, and the claim is inside that area |
| CONSISTENT (weak) | The claim is possible, but no probe is close enough to confirm it |
| INCONSISTENT | At least one probe got a reply faster than light could travel to the claimed place and back |

## Calibration result

The default run tests the tool against a server whose location is already known: AWS's Cape Town region (`ec2.af-south-1.amazonaws.com`), with the claim "Cape Town". If the tool works, it should confirm the claim and rule out every other location.

The run on 16 December 2026 (Globalping measurement `2d0YqP2bAe6gj5tkp00021hBF`, TCP port 443, 25 probes) did both:

- **Verdict: CONSISTENT (strong).** A probe in Cape Town got a reply in 3.61 ms, which puts the server within about 361 km of that probe. The claimed site is 23 km away.
- **Cape Town was the only reference site that fit every probe.** Johannesburg, 1,261 km away, falls outside that 361 km limit, as do Nairobi, Lagos and the European sites.
- **No probe contradicted the claim.** Round-trip times grew with distance: about 20 ms from Johannesburg, 56 to 77 ms from West and East Africa, 140 to 176 ms from Europe and North Africa, and 210 to 283 ms from the US, the Gulf and India.

| Probe | Min RTT (ms) | Server within (km) | Distance to Cape Town (km) |
| --- | --- | --- | --- |
| Cape Town, ZA | 3.61 | 361 | 23 |
| Johannesburg, ZA | 19.98 | 1,998 | 1,261 |
| Lagos, NG | 56.47 | 5,647 | 4,760 |
| Nairobi, KE | 69.33 | 6,933 | 4,104 |
| London, GB | 140.7 | 14,070 | 9,664 |
| Mumbai, IN | 246.4 | 24,640 | 8,242 |

The run also produced a note: probes reached three different addresses (13.246.244.212, 13.246.245.29 and 13.246.249.129), and the report labels this as a likely CDN or anycast front door. Here it is a false alarm. All three addresses are in the same AWS range, and the probes timed them as being in Cape Town, so this is ordinary DNS load balancing within one region. The note is a warning to check further, not proof of a CDN.

The full results are in `report.md` and `report.json`.

## Limits

- It locates the server that answers the connection. A CDN, proxy or API gateway can answer from one place while the model runs somewhere else. The report flags when probes see different addresses.
- Probe coverage is thin in some African countries.
- One measurement is a snapshot. Real verification needs repeated tests over time.
- Next steps: time inference requests to estimate where the model itself runs, and watch for regional failover.

## Licence

Apache-2.0
