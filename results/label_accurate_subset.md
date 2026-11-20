## Accuracy (%) on questions whose documents match the noise label

| Model | 0.0 | 0.2 | 0.4 | 0.6 | 0.8 |
|---|---|---|---|---|---|
| gpt-4.1-mini | 98.47 (n=261) | 96.72 (n=274) | 96.14 (n=285) | 94.93 (n=296) | 87.96 (n=299) |
| gpt-4o-mini | 96.93 (n=261) | 96.35 (n=274) | 94.74 (n=285) | 92.23 (n=296) | 78.6 (n=299) |
| gpt-5.4-mini | 97.7 (n=261) | 96.35 (n=274) | 96.49 (n=285) | 94.93 (n=296) | 90.64 (n=299) |
| gpt-5.4-nano | 97.32 (n=261) | 94.89 (n=274) | 94.04 (n=285) | 90.54 (n=296) | 80.94 (n=299) |
| gpt-6-luna | 97.32 (n=261) | 95.26 (n=274) | 95.09 (n=285) | 93.58 (n=296) | 89.97 (n=299) |

Questions with too few positive/negative documents get topped up with the other kind (authors' processdata), so their real noise level differs from the label. This table drops those questions.
