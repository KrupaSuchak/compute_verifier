# Sovereignty check: `ec2.af-south-1.amazonaws.com`

- **Claimed location:** Cape Town (-33.925, 18.424)
- **Test:** TCP ping to port 443, Globalping measurement `2d0YqP2bAe6gj5tkp00021hBF`, 2026-12-16 11:09 UTC
- **Verdict:** **CONSISTENT (strong)**. A probe in Cape Town, ZA bounds the server within ~361 km, and Cape Town is inside that area.
- **Reference sites consistent with all probes:** Cape Town
- **Note:** probes resolved 3 different addresses (13.246.244.212, 13.246.245.29, 13.246.249.129). Likely a CDN or anycast front door; the result describes the nearest edge, not necessarily the compute.

| Probe | Network | Min RTT (ms) | Server within (km) | Claim distance (km) | OK |
| --- | --- | --- | --- | --- | --- |
| Cape Town, ZA | RSAWEB | 3.61 | 361 | 23 | yes |
| Johannesburg, ZA | Shock Hosting | 19.98 | 1998 | 1261 | yes |
| Lagos, NG | SiteHUB Agency | 56.47 | 5647 | 4760 | yes |
| Lagos, NG | Melbikomas | 56.71 | 5671 | 4760 | yes |
| Accra, GH | Workonline Communications(Pty) | 63.4 | 6340 | 4808 | yes |
| Nairobi, KE | Xcobean Systems | 69.33 | 6933 | 4104 | yes |
| Ruiru, KE | VIJIJI CONNECT | 72.87 | 7287 | 4141 | yes |
| Kampala, UG | Uganda Internet eXchange Point | 77.67 | 7767 | 4084 | yes |
| London, GB | OVH | 140.7 | 14070 | 9664 | yes |
| Roubaix, FR | OVH | 143.1 | 14310 | 9527 | yes |
| Amsterdam, NL | Oracle | 144.7 | 14470 | 9685 | yes |
| Amsterdam, NL | LeaseWeb | 145.1 | 14510 | 9685 | yes |
| Frankfurt, DE | Oracle | 145.4 | 14540 | 9393 | yes |
| London, GB | DigitalOcean | 147.3 | 14730 | 9671 | yes |
| Falkenstein, DE | Hetzner Online | 151.1 | 15110 | 9404 | yes |
| Lauterbourg, FR | Contabo | 153.4 | 15340 | 9274 | yes |
| Fes, MA | BrainStorm Network | 162.4 | 16240 | 7941 | yes |
| Alexandria, EG | TE-AS | 175.3 | 17530 | 7341 | yes |
| Cairo, EG | HUAWEI CLOUDS | 176.4 | 17640 | 7241 | yes |
| Buffalo, US | HostPapa | 210.3 | 21030 | 13032 | yes |
| Dubai, AE | M247 | 236.5 | 23650 | 7630 | yes |
| Mumbai, IN | Oracle | 246.4 | 24640 | 8242 | yes |
| Abu Dhabi, AE | Emirates Internet | 272.8 | 27280 | 7522 | yes |
| Los Angeles, US | HostPapa | 276.2 | 27620 | 16050 | yes |
| Bengaluru, IN | RACKVOLT CLOUD SOLUTIONS | 282.6 | 28260 | 8138 | yes |

## Method and limits

- Round-trip time sets an upper bound on distance: ~100 km per ms (light in fibre, real routes are slower, so true bounds are tighter than shown - the test is conservative).
- It locates the server that answers the connection. A CDN, proxy or gateway can answer from one place while the model runs elsewhere.
- Probe coverage in some African countries is thin, which weakens confirmation there.
- This is a prototype: one measurement, one point in time.