# The World in One Day — Sunday, 6 December 2026

[![make.fun competition](https://make.fun/badge/competition/news-image-20261206)](https://make.fun/bounty/news-image-20261206)
[![make.fun rank](https://make.fun/badge/rank/news-image-20261206/samidyt)](https://make.fun/bounty/news-image-20261206)
[![make.fun reward](https://make.fun/badge/reward/news-image-20261206)](https://make.fun/bounty/news-image-20261206)

A one-page newspaper front page that sums up Sunday 6 December 2026's
world news in a single image: the Fort Hood firing-squad execution, the
deadly expressway tunnel fire in China, the hostage killings at Pakistan's
Reko Diq mine, the Saudi-led coalition's response to Houthi threats, and
the MI6 chief's toll of Russian troops killed in Ukraine — plus the day's
other headlines in the "Also" strip.

## How it works

`main.py` (Python 3.13, standard library only) reads `news.json` and draws
the front page with an embedded 5x7 bitmap font — no system fonts, no
network, no timestamps — writing a deterministic 1024x1024 PNG.

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Running it twice produces byte-identical output (verified: sha256
`87979571ce1693f94b432b69e05bfb44b2afba05de47e32c7eded1b6c0fb7ba3`,
17,988 bytes, 1024x1024, valid PNG).

## Sources

Stories as reported on 6 December 2026 by BBC, AP, Reuters, SCMP,
Japan Today and CNBC: the Fort Hood execution (first US military
execution since 1961), the Fujian tunnel fire (26 killed), the Reko Diq
mine attack (eight hostages killed, all seven gunmen killed), the
Saudi-led coalition's "decisive military response", the MI6 chief's
figure of more than 600,000 Russian troops killed, Bitcoin halved in a
month, Democrats pressing a curb on the Iran war, the UN chief on
reopening Hormuz, and Luigi Mangione seeking a 25-year maximum sentence.
