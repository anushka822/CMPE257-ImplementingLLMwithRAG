## Closed-book check: accuracy (%) with and without documents

| Model | n | No documents | 5 good documents (noise 0.0) |
|---|---|---|---|
| gpt-4.1-mini | 300 | 47.0 | 97.67 |
| gpt-4o-mini | 300 | 67.67 | 96.33 |
| gpt-5.4-mini | 300 | 69.67 | 96.67 |
| gpt-5.4-nano | 300 | 49.33 | 96.0 |
| gpt-6-luna | 300 | 77.67 | 96.0 |

RGB assumes models can't answer from memory (questions come from 2023 news). High no-document accuracy means a newer model already knows many answers.
