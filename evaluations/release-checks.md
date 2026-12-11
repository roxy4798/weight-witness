# Local release checks

Checked on Windows on 12 December 2026. Both the Codex skill-creator validator and the Agent Skills reference validator accepted this skill. Each of the three published JSON inputs and its actual CLI output passed Draft 2020-12 schema validation. The benchmark produced the same report under both interpreters.

| Interpreter | Unit and CLI tests passed |
| --- | ---: |
| Python 3.11.7 | 8 |
| Python 3.13.12 | 8 |

Benchmark stdout from the checkout root

```json
{"ordered_pairs": 200, "single_setting_strict_sign_correct": 148, "verified_minima_and_witnesses": 200}
```

Runtime import review found only the Python standard library and modules inside this repository. Release-file scanning used Gitleaks 8.30.1 with its default rules. It returned zero detections. Pattern scanning cannot establish the absence of all sensitive information. The CI workflow pins its actions to commit hashes and requests read-only repository contents. GitHub-hosted jobs require publication.
