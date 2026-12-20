# Roadmap / ideas

## Pinned: browser-based alternative to VEE (20 Dec 2026)
Plan: a **web app plus a small bridge**.
- The web page holds the panels, live plots, theory and instructions (HTML/JS).
- A small Python bridge (FastAPI or Flask) receives the settings from the page and sends SCPI to the 33600B at `10.32.82.x:5025`. It can whitelist commands and lock each user to their own bench.
- Possible host: Seneca **MyApps**, the college's cloud apps system, which already serves GNU Radio, VEE Pro, VSA and others.
- Open questions:
  - Confirmed by Harry: VEE Pro launched from MyApps already talks to the bench instruments in the lab, so MyApps apps can reach the instruments. Still to check: whether MyApps runs apps on the lab PC itself (app streaming) or on a remote server. Either way the bridge should reach the benches.
  - Would IT host a custom web app or bridge there, or should the bridge be a portable .exe on the lab PCs?
- What carries over from the VEE work: the SCPI strings, the panel layouts, and the theory/prediction formulas.

## Next VEE programs
- ASK/FSK/PSK (start from Keysight's `psk.vee` ideas)
- Frequency sweep / filter response
- Square/pulse harmonics (duty cycle)
