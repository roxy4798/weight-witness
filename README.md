# Weight Witness

![Project mark](assets/mark.svg)

A decision analyst can be confident about relative scores and still disagree with a colleague about importance. Weight Witness tests whether every feasible weighting preserves a proposed choice. A losing comparison includes weights that another person can enter in a spreadsheet to reproduce the reversal.

## Run locally

Use Python 3.11 or later. Extract or clone the complete repository into a directory named `weight-witness`, open a terminal there, and run the following commands. The CLI uses the Python standard library.

```sh
python scripts/run.py examples/housing-choice.json
python -m unittest discover -s tests
python benchmarks/run.py
```

A successful call prints one JSON receipt on stdout. Invalid requests return 2 and a JSON error on stderr. To use a skill host, place the entire directory in a supported skill location. The host must be able to invoke local Python. Agent instructions live in [SKILL.md](SKILL.md).

## Try three decisions

| Input file under `examples/` | Question | What to inspect |
| --- | --- | --- |
| [support-tool.json](examples/support-tool.json) | Does Cedar win for every allowed response-time and coverage trade-off? | Cedar's minimum margin stays positive. |
| [housing-choice.json](examples/housing-choice.json) | Can extra space outweigh a shorter commute? | At 20% commute and 80% space, Central loses by 0.24 normalized points. The reverse pair has a different witness. |
| [archive-migration.json](examples/archive-migration.json) | Which storage proposals can lose when integrity, retrieval, and cost compete? | Inspect the six ordered pairs and reproduce each winning rival's score. |

Use benefit scores on a common 0–10,000 scale. A larger value is always preferable. For example, convert raw latency to a utility using a documented scale before entering it. Weight limits also use integer basis points and must admit a total of 10,000. Each alternative covers all criteria. Limits are 32 alternatives, 32 criteria, and 1 MiB per file. [Input schema](schemas/input.json) · [Receipt schema](schemas/output.json)

## How the witness is constructed

For each ordered pair, subtract the rival's score vector from the candidate's. Start with every weight at its lower bound. Allocate the remaining weight in ascending order of score difference, respecting each upper bound. Moving weight from a higher difference to a lower one can only reduce the margin. Once the allocation ends, every available improvement of this kind is exhausted. Sorting equal differences by identifier makes the witness reproducible. The integer minimum is exact, including for continuous weights between the same integer endpoints, since this construction attains the linear bound optimum.

The engine performs one sort per ordered pair. With A alternatives and C criteria this requires O(A² C log C) time. The receipt stores O(A² C) witness entries. The CLI attaches a SHA-256 digest of the original UTF-8 request bytes. A digest identifies the input used and does not authenticate the observations.

## Where it fits

Scikit-Criteria offers multiple decision-analysis methods in the scientific Python stack. Weight Witness implements one additive utility model with interval-constrained weights and exports a minimizing assignment for every rival. This gives an agent a small offline verification contract. The underlying optimization is established. [Scikit-Criteria documentation](https://scikit-criteria.quatrope.org/en/latest/)

The analysis assumes fixed comparable scores, independent bounds coupled only by the total weight, and additive utility. A losing pair proves that a candidate can lose. Whether a candidate can beat every rival simultaneously is a separate feasibility problem. No inference about the probability of a preference setting is available.

## Evaluation and security

An exhaustive finite oracle checked 200 ordered comparisons across 100 seeded, three-criterion scenarios. All 200 minima agreed, and each witness satisfied the bounds and reproduced its margin. A single feasible weighting classified the sign of a strictly guaranteed win correctly in 148/200 comparisons. Cases concentrate around near ties and narrow intervals so the oracle can enumerate all feasible assignments. This result concerns this fixture generator only. Eight unit and CLI tests passed locally, including tie handling, infeasibility and malformed requests. Reproduce with the commands above.

The CLI reads the named regular file and writes JSON to its output streams. It rejects duplicate keys, non-finite JSON constants, out-of-range integers, unexpected fields, oversized requests and unsupported identifiers. Rankings are conditional on the input. Keep commercially sensitive scores in authorized workspaces. For contributions, include a small score table, its bounds, and an independently computed expected witness or margin. See [CONTRIBUTING.md](CONTRIBUTING.md).

[Release checks](evaluations/release-checks.md) · [Independent review](evaluations/independent-review.md) · [Candidate selection](research/selection.md) · [Host compatibility](docs/compatibility.md)
