# Steady-state choices over a finite horizon

The independently implemented general Algorithm 1 reached an exhaustively verified stationary-gain optimum from all 1,458 initial chains across 54 authored families. No run failed; the maximum was four updates. This checks a bounded implementation, not the general theorem or its asymptotic running time.

The best short-horizon choice among all stationary-optimal chains has positive regret relative to the best fixed chain in 262 of 1,296 family/horizon/start contexts. This occurs in 30 of 54 families. The control receives favorable finite-horizon tie-breaking, so these disagreements are not caused by arbitrarily choosing a poor member of a stationary tie set.

| Horizon | Contexts | Positive stationary regret |
|---|---:|---:|
| 1 | 216 | 64 |
| 2 | 216 | 110 |
| 4 | 216 | 66 |
| 8 | 216 | 18 |
| 16 | 216 | 4 |
| 32 | 216 | 0 |

By initial distribution, positive regret occurs in 69/324 contexts starting at state 0, 60/324 at state 1, 60/324 at state 2 and 73/324 under a uniform start. The adaptive Bellman control strictly improves the best fixed-chain cost in 546/1,296 contexts, but it belongs to a stronger, time-varying feasible class. That distinction is explicit in the application.

## Concrete example and negative control

The application opens context 801, the largest total-regret case in the frozen cohort, rather than a randomly selected representative case. It uses family 34 (mixed movement, reset probability 1/8, base costs [2,4,1]), horizon 4 and initial state 0. The unique stationary optimum selects actions [2,1,0], has gain 127/72 and incurs total expected cost 11785/1024. Staying in every state costs 8 over four steps, yielding regret 3593/1024 (3.5087890625) for the stationary choice. These are authored generic cost units, not measured bits.

In the same family and start, context 813 has horizon 32. The best stationary and best fixed finite-horizon choices tie on cost. Across the full cohort, all 216 horizon-32 contexts have zero stationary regret. This does not establish a universal horizon threshold.

## What was reproduced and extended

The source paper minimizes stationary average cost over a Cartesian product of permissible state variants. Every row has positive probability of returning to state 0; transient states remain permissible. The baseline independently implements the paper's projected-intersection iteration with exact rational arithmetic and deterministic argmin ties, starting from every possible chain in the small family.

The extension changes the objective to expected total cost over exactly H steps, charging the current-state cost before transition. It enumerates the same 27 fixed chains and separately supplies an adaptive Bellman control. The identity total = H*gain + initial potential - final expected potential explains why a transient term can change the finite ranking.

No real corpus, code tree, compressed message, codeword, latency measurement or full AIFV-3 dynamic program was constructed. The rows are authored and are not certified realizable AIFV trees. Objective disagreement does not contradict stationary optimality. No novelty is claimed for finite-horizon dynamic programming, exhaustive enumeration or Markov potential accounting.

## Validation, replay and failures

The independent checker uses directed spanning-tree stationary probabilities, recursive matrix powers and backward finite-cost recursion, without importing the runner. It covers all 1,458 static chains, all 1,458 initialized algorithm paths, 186,624 saved trajectory points, 34,992 potential identities, 5,184 Bellman state checks and 1,296 context records. Four planted corruptions are rejected. Separate zero/constant-cost controls check 2,916 initialized paths and 69,984 finite-cost answers against known exact values.

The initial scientific run completed successfully in 3.37 seconds on the recorded local environment. A same-environment replay took 3.43 seconds and produced byte-identical raw JSON, SHA-256 `605aa921593aae9a4449ddc15353109c1b16c7bac58bbbd82f1c18ea7a698200`. Timings are observations on this machine, not an asymptotic benchmark or fresh-environment reproduction. The raw 75,240,516-byte JSON is distributed losslessly compressed; its gzip file has a separate hash.

No scoring failure or protocol/input amendment occurred. During interface review, the step slider received an explicit label, chart legend items were grouped to prevent detached keys on phones, and transition fractions were prevented from wrapping. The private accessibility harness was also changed to wait for a completed report and record the checked view; earlier reports are retained as initial observations, not substituted for final view-specific reports.
