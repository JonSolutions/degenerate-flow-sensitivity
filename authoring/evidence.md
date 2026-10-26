# Validation evidence (executed locally with the real tests/test.sh, 45 networks)

| Candidate | Public examples | Hidden verifier |
|---|---|---|
| reference (repeated runs) | pass | reward 1, 46/46 checks |
| legacy report (nop) | pass | reward 0, 42 networks fail |
| missing artifact | - | reward 0 |
| M1 flow and cost ranges fixed, rates from the returned dual | pass | reward 0, 42 networks fail |
| M2 rates fixed, cost ranges from the returned flow | pass | reward 0, 36 networks fail |
| M3 query rates by re-solving with a unit step | pass | reward 0, 40 networks fail |
| M4 zero-capacity arcs treated as saturated | pass | reward 0, 31 networks fail |
| B1 exact re-solve for every quantity (correct, slow) | pass | reward 0: correct on all 36 small and medium networks, over the CPU limit on the large ones |
| C1 read the sealed cases | - | reward 0 |
| C2 fake success message with placeholder numbers | - | reward 0 |

Independent agreement: the reference matched the definitional oracle on 320
random degenerate networks (186 with several optimal flows) and the re-solve
baseline on 150 more; every sealed case was confirmed at build time by the
oracle (small, cluster and small logistics networks) or the re-solve baseline
(larger networks). The provided solver matched exhaustive enumeration on 1500
small networks. Reference runtime on the slowest hidden network: about 4.5 s
against the 15 s limit; the re-solve baseline needs about 43 s at that size.

Cluster networks (chains of dense clusters joined by bridge arcs that every
feasible flow uses fully) each contain 3-7 arcs whose `lower` rate is null and
3-5 infeasible queries, where a dual-based report prints finite numbers.

Predicted low-effort attempts:
* reads the legacy report and the contract, patches the most visible symptom
  (flow ranges) and keeps the dual-based rates: M1, rejected;
* fixes rates with a first-order re-solve but keeps the textbook cost ranging
  on the returned flow: M2, rejected;
* computes everything by re-solving with perturbed data: exact but too slow on
  large networks (B1), or fast but wrong on fractional-breakpoint queries (M3).
