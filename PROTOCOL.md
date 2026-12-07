# First Steps — prospective protocol v1

## Question and scope

Independently implement Algorithm 1 of Golin, Hosseini Dolatabadi and Zamani, Better Algorithms for Constructing Minimum Cost Markov Chains and AIFV Codes, arXiv:2405.06831v1. The baseline chooses one permissible transition/cost row of each type to minimize stationary gain. All rows must have nonnegative costs/probabilities, sum to one, and q0 > 0; transient states are allowed. This is a bounded implementation of the general minimum-cost Markov-chain algorithm, not the full AIFV code-tree construction, binary-search algorithm or asymptotic benchmark.

The extension asks how a fixed short horizon changes chain selection. The motivating appendix starts encoding in T0, but the authored rows here are generic Markov states, not certified AIFV trees. No bits, compression rate, corpus performance or novelty claim will follow from the generic fixture costs.

## Frozen cohort, compute budget and stopping

54 families: reset probabilities 1/32, 1/8, 1/2; three movement topologies (cycle, hub, mixed); all six permutations of state base costs [1,2,4]. Each family has three state types with three row choices, hence 27 static chains. The stay/move/jump cost is base cost + action index. Each transition row is epsilon times reset-to-zero plus (1-epsilon) times the specified destination distribution. The first action stays; the other movement rules are frozen in inputs/families.json. Every row has q0 >= epsilon > 0. No sampled data or random seeds.

Evaluate horizons 1,2,4,8,16,32 and four initial distributions (three point masses and uniform), giving 1,296 family/horizon/start contexts. Cost accrues for the current state before transition, for exactly H steps (times 0 through H-1). Report total and per-step expected cost; make comparisons on exact totals. Complete one fixed sweep. Hard safety limit: 1,000 Algorithm-1 updates per initial chain, marking any exceeded case as failed rather than dropping it. Preserve first failures. No input, objective or endpoint tuning after scoring.

## Baseline and strong controls

For each of the 27 chains in each family, solve the paper's multi-typed intersection exactly with the state-0 potential fixed at zero. Algorithm 1 starts from each of these 27 intersections. At each step choose the smallest-index minimizer of each type's f_k, solve its selected intersection and stop only when the projected potentials agree exactly. Record every chain, potential and gain in each path. A repeated nonfixed point or safety limit is a failure. Return the minimizing chain at the fixed point. Validate termination and gain against exhaustive enumeration of all 27 chains; this does not prove the general theorem or polynomial runtime.

For finite horizons, the stationary control is the BEST finite-horizon cost among all stationary-gain-optimal chains. This gives that control knowledge of the horizon/start and avoids attributing a tie-breaking artifact to the objective. The extension chooses the best STATIC chain among all 27 under the same horizon/start. Also save a greedy immediate-cost chain and the stationary set's worst finite cost as explicit secondary controls. Exact ties choose the lexicographically first tuple.

A stronger time-varying Bellman control may choose a row separately for each state and remaining time. It is a different feasible class, and its result must be labeled adaptive. Save its values and minimizing actions for all remaining times up to 32. Do not compare it as though it were constrained to a static chain.

## Prospective endpoints

Primary: number of contexts where the best stationary set incurs strictly positive finite-horizon regret relative to the best static chain; exact regrets by horizon and start; number of families with any such disagreement; and maximum exact regret with its full case identity. Secondary: adaptive-versus-static exact improvements, greedy regret, stationary tie-set range, Algorithm-1 update/path counts and failures. Retain all 54 families, all 1,458 static chains, all 1,458 initialized iteration paths and all 1,296 contexts. Zero and tie outcomes are findings. There is no sampling uncertainty; expectations over these finite Markov chains are computed exactly, without confidence intervals. No extrapolation to natural sources.

## Independent validation and replay

Runner uses Fraction Gaussian elimination for hyperplane intersections and forward distribution propagation for static finite costs. Independently written checker derives stationary probabilities using directed spanning-tree weights, checks gains and intersection identities, and derives finite costs using backward value recursion. It validates every baseline path's greedy row choices and fixed point, all static objective/tie choices, all Bellman minima and every primary/secondary endpoint. Check the finite-horizon telescoping identity total = H*gain + initial_potential - final_expected_potential, using the paper potential convention. Include H=1 immediate-cost controls, positive q0 and normalized rows, stationary distribution residuals, nonincreasing Algorithm-1 gains, and constant-cost auxiliary families where all total costs equal H*c.

Planted corruptions must be rejected for one stationary gain, one static finite cost, one algorithm path row choice and one adaptive Bellman choice. Rerun the study in the same environment and require byte-identical scientific JSON. Timings/environment are separate records. A same-environment replay is not a fresh-environment reproduction.

## Application and release

Build a companion called First Steps. Open a saved family/horizon/start, compare stationary, finite-static, greedy and adaptive choices, inspect transition rows and the exact transient-cost trajectory, replay Algorithm-1 intersections, filter the census and export selected evidence. Label saved replay versus display calculations; handle invalid/loading/empty/error/recovery. Use a distinctive readable layout, actual desktop/phone browser checks and verified downloads. Publish only reviewed authored code/inputs/results/site and source attribution, keeping acquired PDFs and private outreach excluded. No message will be sent.
