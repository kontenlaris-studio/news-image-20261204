<div align="center">
  <img src="assets/logo.png?v=1" width="280" alt="news-image-20261204 logo">
  <p><em>One image that sums up 4 December 2026 — CHIPS ON TRIAL.</em></p>
  <p>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931" alt="Python"></a>
    <img src="https://img.shields.io/badge/License-MIT-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931" alt="MIT License">
    <img src="https://img.shields.io/badge/By-Kontenlaris%20Studio-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931" alt="By Kontenlaris Studio">
  </p>
</div>

# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kontenlaris-studio/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kontenlaris-studio/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One image that sums up 4 December 2026 — for the make.fun bounty **Sum up 4 December's world news in one image**.

> **CHIPS ON TRIAL** — three-hour Senate grilling, chips smuggled to China, both parties warning national security is at risk.

Nvidia CEO Jensen Huang testified for three hours before the US Senate Banking Committee on Thursday 3 December, grilled by senators of both parties over Nvidia AI chips reaching China in breach of export controls. Chair Tim Scott said national security had been jeopardised; ranking Democrat Elizabeth Warren said Huang had lied. Huang admitted he believed computers were being smuggled into China carrying Nvidia chips — two days after a marathon House session, and after his resignation and rehiring at President Trump's urging. The committee also voted to subpoena Commerce Secretary Howard Lutnick if he skips a 17 December hearing on how strictly export controls were enforced. The image draws the hearing itself: the witness in his black leather jacket at the table, the dais with Scott and Warren, a gavel resting between them, and the evidence screen — a glowing AI chip with a dashed red route to China — one scene, three verified facts, one date stamp.

Sources: Reuters (3 Dec 2026), USA Today (3 Dec 2026).

## Run it

```sh
python3 main.py
```

Writes the image to `/output/entry.png` (1024×1024, deterministic — identical bytes on every run, no network at render time). Verify with:

```sh
python3 main.py && sha256sum /output/entry.png
python3 main.py && sha256sum /output/entry.png   # same hash, 18,766 bytes
```

The renderer is pure Python standard library: a software RGB canvas, a built-in 5×7 pixel font, and a hand-rolled PNG encoder — every shape, flag and face is drawn in code, so the image needs no asset files.

---

<sub>Entered on [make.fun](https://make.fun/?ref=e1py682r&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>

Made with [make.fun](https://make.fun/r/e1py682r)
