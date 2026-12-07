# The World in One Day — Sunday, 6 December 2026

[![make.fun competition](https://make.fun/badge/competition/news-image-20261206)](https://make.fun/bounty/news-image-20261206)
[![make.fun rank](https://make.fun/badge/rank/news-image-20261206/samidyt)](https://make.fun/bounty/news-image-20261206)
[![make.fun reward](https://make.fun/badge/reward/news-image-20261206)](https://make.fun/bounty/news-image-20261206)

A one-page newspaper front page that sums up Sunday 6 December 2026's
world news in a single image: Israel's killing of Hamas military chief
Nafez Sabih in Gaza, Chuck Schumer's decision to retire in 2028, Gadi
Eisenkot forming a new Israeli government, the Houthi drone strike on
Riyadh's Al Faisaliah Tower, and Adama Barrow's third-term win in
Gambia — plus the day's other headlines in the "Also" strip.

## How it works

`main.py` (Python 3.13, standard library only) reads `news.json` and draws
the front page with an embedded 5x7 bitmap font — no system fonts, no
network, no timestamps — writing a deterministic 1024x1024 PNG.

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Running it twice produces byte-identical output (verified: sha256
`6c35c04caac647ccca41a15efcd0d181849789b8460af6002acc5c802792c250`,
17,771 bytes, 1024x1024, valid PNG).

## Sources

Stories as reported on 6 December 2026 by AP, Reuters, BBC, NPR, CNN,
The New York Times and US Central Command: Israel's killing of Hamas
military chief Nafez Sabih in a pre-dawn Gaza strike; Chuck Schumer
announcing he will not seek re-election in 2028; Gadi Eisenkot informing
President Herzog he has formed a new Israeli government; a Houthi drone
striking Riyadh's Al Faisaliah Tower; Adama Barrow winning a third term
in The Gambia; CENTCOM saying "incorrect targeting" by another US
aircraft downed the F-16; four NATO states urging Russia to accept an
immediate ceasefire; Isack Hadjar's maiden Formula 1 pole in Abu Dhabi;
and ESA's Gaia mission releasing a two-billion-star map.
