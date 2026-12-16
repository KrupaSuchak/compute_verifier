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

## Limits

- It locates the server that answers the connection. A CDN, proxy or API gateway can answer from one place while the model runs somewhere else. The report flags when probes see different addresses.
- Probe coverage is thin in some African countries.
- One measurement is a snapshot. Real verification needs repeated tests over time.
- Next steps: time inference requests to estimate where the model itself runs, and watch for regional failover.

## Licence

Apache-2.0
