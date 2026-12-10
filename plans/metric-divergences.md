# Metric divergences from the published definitions

A working tracker, not a design doc. Audited 2026-12-04 across `src/lib/metrics`,
`src/lib/gumbel.ts` and the `geoglows-forecast-eval` batch stages.

Each item is a place where a metric is computed differently from how its source
publication defines it. **Most of these are not defects.** They are inherited from
the reference notebook, and the standing principle is:

> we should do exactly what geoglows does, not make any of our own assumptions —
> this app is meant to evaluate the geoglows methods, so if we change things we
> are not doing that.

So for group A the decision is almost always *how to report it*, not *whether to
change it*. Group B is code this project owns outright, where the choice is open.

RPS and the Brier score are deliberately excluded — they are tracked separately.

Work the items in any order. For each: pick an option, write the outcome on the
**Resolution** line, tick the box.

**Status: all nine resolved** (A1–A6, B1–B3), last on 2026-12-07. Nothing here is
waiting on a decision. Four changed behaviour or output; the rest were documented and
deliberately left alone.

**One caution about the numbers quoted in the resolutions.** The evaluation target is a
future model version, not RFS as it ships today, so figures measured on the current
archive are testbed results and may not hold. The divergences themselves are
structural — they are properties of the metrics and of the gauge records, so they
survive a model change — and so is everything in A2 and A3, since the observed-side
return periods come from the gauge record and never move with the model. What is NOT
durable is any figure describing how the *forecast* behaves: the 18.3% -> 10.5% in A4
and the BSS and resolution figures beside it are the clearest examples. Re-measure
those against the new model before quoting them or acting on them.

A5 and A6 are on the structural side, and are worth keeping in view when choosing the
metric set: both are properties of the scoring rule and the event, measured on
synthetic matrices rather than on any model output, so they will hold for whatever
model is evaluated next. They are the reason CSI stays in the set despite not being a
skill score — it is the only categorical score here that is comparable across
events.

---

## Group A — inherited from the notebook

### A1. Annual maxima are taken on the UTC calendar year, not a water year

- [x] Resolved — 2026-12-04, not a concern

**Where** `src/lib/gumbel.ts:19` (`getUTCFullYear`), ported verbatim to
`scripts/event_eval/gumbel.py:40` (`datetime64[Y]`). No water year exists anywhere
in either repo.

**What the literature says** Flood-frequency analysis uses a water year precisely so
a single flood season is not split across two calendar years. A season straddling
1 January yields two moderate maxima instead of one large one, which biases every
fitted return level **low**.

**Why it matters here** Worst for Southern Hemisphere and monsoon rivers, which are
a large share of the gauge network. The RP levels are the spine of every categorical
score, so the bias propagates into the contingency matrix, Brier and RPS.

**Options**
1. Leave as is, document the bias in the Overview tab's methodology notes.
2. Add a per-gauge water-year offset and refit — breaks bit-for-bit parity with the
   notebook, and changes every published number.
3. Leave as is but measure the size of the effect on a sample of monsoon gauges, so
   the note can state a magnitude rather than a direction.

**Resolution:** Option 1 — leave as is. The gauge network is global, and the water
year falls in a different place in every climate, so there is no single offset to
apply; a correct fix would need a per-gauge water year, which is not worth it. Not a
concern. Option 3 stays available if a methodology note ever needs to quote a
magnitude rather than a direction.

---

### A2. The Gumbel moment fit uses population sd (ddof=0), not sample sd

- [x] Resolved — 2026-12-04, measured and left as is

**Where** `src/lib/gumbel.ts:35-36`, `scripts/event_eval/gumbel.py:55`.

**What the literature says** The method-of-moments Gumbel estimator is defined with
the unbiased sample standard deviation. Using ddof=0 makes the scale parameter low,
and every return level with it; the effect grows as the record shortens.

**Note** The codebase is internally inconsistent about this: `src/lib/metrics/kge.ts:142`
uses ddof=1 for the same quantity, also documented as "matching the notebook".
Whatever is decided here, the two comments should stop contradicting each other.

**Options**
1. Leave both, add a note reconciling the two comments.
2. Change Gumbel to ddof=1 — departs from the notebook, shifts every RP level up.
3. Quantify first, then decide.

**Measured 2026-12-04** over all 24,546 gauge fits in `gauges_grid.parquet`. The
stored levels reproduce exactly from the stored `mu`/`sd` (max relative difference
0.00e+00), so this measures the real fit path, not a model of it. Switching to ddof=1
moves the return level by, as a median:

| | sigma coef | all gauges | tier A | tier B | worst 1% |
|---|---|---|---|---|---|
| RP2 | **-0.164** | **-0.12%** | -0.09% | -0.47% | 2.96% |
| RP5 | +0.720 | +0.32% | +0.26% | +1.36% | 6.59% |
| RP10 | +1.305 | +0.46% | +0.39% | +1.98% | 9.60% |
| RP25 | +2.044 | +0.58% | +0.49% | +2.49% | 12.22% |
| RP50 | +2.592 | +0.64% | +0.54% | +2.79% | 13.61% |
| RP100 | +3.137 | +0.68% | +0.58% | +3.01% | 14.79% |

Two things this corrects in how the item was first written:

- **The direction is not uniform.** The sigma coefficient of the fit is
  `0.7797*y_T - 0.45`, which is **negative at RP2** and positive above it. A larger
  sigma therefore *lowers* the 2-year level and *raises* every level above it. The
  original wording — "the scale is low, and every return level with it" — was wrong
  at RP2.
- **The magnitude is far smaller than the sigma error.** The 4.6% figure quoted
  before is the error in **sigma**, not in the level; mu does not move, so the level
  change is damped. On tier A it is under 0.6% everywhere.

**Resolution:** Option 1 — leave the code, reconcile the comments. The standing
principle settles the direction, and the numbers say the change would not be worth
making anyway: at RP2, which carries nearly all the categorical and Brier work, the
median move is 0.12%, and on the 19,601 tier-A gauges nothing moves more than 0.6%.

What was changed, comments only: `src/lib/gumbel.ts:35` now carries the measurement,
the sign flip at RP2, and a note that `kge.ts`'s ddof=1 is not an inconsistency to
"fix" — the notebook uses a different numpy call on each path.
`src/lib/metrics/kge.ts:142` and `scripts/event_eval/gumbel.py:55` point back at it.
Lint, tsc and the kge/references tests all pass.

**Hands A3 its argument:** the entire cost here is carried by short records — tier B
moves 3% at RP100 and the worst 1% of gauges move 15%. Those are exactly the fits A3
is about, and they are untrustworthy for reasons that have nothing to do with ddof.

---

### A3. Two annual maxima are enough to fit, and RP levels run to 100

- [x] Resolved — 2026-12-04, disclosure added; the fit is unchanged

**Where** `src/lib/gumbel.ts:31` (`maxima.length < 2` is the only guard),
`src/lib/types.ts:32` (`RP_LEVELS = [2, 5, 10, 25, 50, 100]`).

**What the literature says** Guidance generally wants 10+ years of annual maxima,
and discourages extrapolating much beyond twice the record length. An RP100 level
fitted from 2 points is not a return level in any documented sense.

**Measured** In the grid run the gauge fits split into tier A — 19,601 gauges,
minimum 20 years, median 54 — and tier B — 4,945 gauges, minimum 2, median 11.
`fc_tier` already travels with every map row, which is the right guard.

**Options**
1. Leave the fit, suppress RP25/50/100 in the UI when `nyears` is below a cutoff.
2. Leave everything, show the record length beside any RP-derived number.
3. Raise the minimum from 2 and refuse to fit below it — changes which gauges score
   at all.

**Measured 2026-12-04.** Draw `n` annual maxima from a KNOWN Gumbel, fit with the
app's exact estimator, compare the fitted level to the truth. 20,000 trials per row,
ratios so it is scale-free (`scratchpad/a3_years.py`):

| years | RP100, median | RP100, p10-p90 |
|---|---|---|
| 2 | **0.48x** | 0.06 - 1.27 |
| 3 | 0.65x | 0.22 - 1.35 |
| 5 | 0.78x | 0.38 - 1.35 |
| 10 | 0.88x | 0.56 - 1.32 |
| 20 | 0.94x | 0.68 - 1.25 |
| 50 | 0.97x | 0.80 - 1.18 |

**The error is not symmetric noise — it is one-sided.** At two years the 100-year
level is typically HALF the true one, because a handful of maxima is unlikely to
contain the tail the fit extrapolates towards. A too-low threshold is crossed too
easily, so events are filed as RARER than they were.

**A second finding, CORRECTED 2026-12-07.** It was first written here as "at n=2 the
RP2 threshold goes negative", a short-record pathology. **That was wrong**, and the
error was in the simulation: it drew from a Gumbel with location 0, which produces
negative "annual maxima". Real discharge cannot be negative.

Re-derived: `Q2 = mu - 0.1642*sigma`, so a non-positive Q2 needs the annual maxima to
have a CV above `1/0.1642 = 6.09`. The population CV of `n` non-negative numbers
cannot exceed `sqrt(n-1)`, so this is **arithmetically impossible below 39 annual
maxima** — a short record is precisely the case where it CANNOT happen.

It is real but rare, and it is a different animal: a long record of an INTERMITTENT
river, mostly zero or near-zero yearly maxima with a few large ones. Measured over
24,546 real fits, **2 gauges** trip it at RP2 and none at RP5 or above; CV of annual
maxima runs median 0.52, p99 2.17, max 9.91. The remedy is not more data — Gumbel is
the wrong distribution for an intermittent record.

**Fixed 2026-12-07.** `returnPeriodsFromSeries` now OMITS any level the fit places at
or below zero, in `src/lib/gumbel.ts` and mirrored in `scripts/event_eval/gumbel.py`.

Omitted rather than clamped: every discharge reading is above zero, so a threshold of
0 still makes every timestep an exceedance — clamping turns a visibly broken ladder
into a silently broken one. An absent key is already handled everywhere, because every
consumer gates on `Number.isFinite` (`floodCheck`, `contingencySeries`,
`biasHydrograph`, `orderedThresholds`, `csiByLead`, `helpers`), and `classifyValue`
returns NaN for the whole timestep when the bottom rung is missing — so the
contingency table comes back EMPTY rather than full of false hits, and SetupTab renders
the gap as "—" with the notice explaining it.

No level that was already positive moves, so nothing previously valid changed. New
`tests/lib/gumbel.test.ts` pins it: the intermittent case (39 dry years + one flood,
CV 6.24) drops RP2 and keeps RP5-RP100, and no input produces a non-positive
threshold. Lint, tsc and the full suite pass.

**Resolution:** Option 2 — the fit is untouched, the app now says what it rests on.
Added `RecordLengthNotice` to `src/components/SetupTab.tsx`, rendered under the
historical upload:

- at 10+ years, one quiet line: the number of annual maxima and the band a fitted
  RP100 falls in at that length
- below 10 years, a warning box carrying the simulated median and p10-p90 for the
  user's actual record length, and saying plainly that RP25 and above are not
  measurements
- separately, and at any length, it flags any RP threshold that came out at or below
  zero, names the levels, and explains it is a short-record artefact rather than a
  property of the river

Nothing about the computation changed, so the fidelity principle is untouched: this is
disclosure, not method. Lint, tsc and the full suite (402 tests) pass.

**Deliberately NOT done:** option 1, suppressing RP25/50/100 below a cutoff. That
changes what the app reports rather than what it discloses, and it is the user's
judgement to make with the numbers now in front of them. It stays available and is a
small change if wanted.

**Still open:** the app has no positivity guard on RP thresholds — the notice warns but
`classifyValue` will still happily use a non-positive threshold. Guarding it properly
is a separate change with its own blast radius.

---

### A4. The contingency matrix uses a different threshold on each side

- [x] Resolved — 2026-12-07, consequence documented in the app

**Where** `src/lib/metrics/contingency.ts:127` (documented as "dual-threshold"),
`:134-135` (`obsRp`, `simRp`), `:185`.

**What the literature says** Standard categorical verification uses **one** event
definition on both sides of the table. Classifying observations on the gauge's RP
and forecasts on the model's RP means the diagonal is "both series were at the same
percentile of their own distribution", not "the forecast got the category right".

**Why it is defensible** It is the same split deliberately adopted for the Brier
thresholds on 2026-12-03, and for the same reason: the model's RP2 is a median 0.75x
the gauge's, so a shared threshold charges the forecast the reach-level bias before
the weather is considered.

**Consequence** POD, FAR, CSI, HSS and MCC here measure relative-exceedance
agreement, not warning performance. They should not be quoted as warning skill.

**Options**
1. Keep, and relabel in the UI so the scores are not read as warning performance.
2. Keep, and add a single-threshold variant beside it for the operational reading.
3. Switch to the gauge threshold on both sides — makes the scores operational and
   reintroduces the model's bias into every one of them.

**Already settled, and already measured.** Option 3 is out twice over: the split is a
user decision of 2026-12-03 ("I want the gauges to use the gauge return periods and
the forecast to use the model return periods"), and the app's matrix mirrors the
notebook. Option 2 duplicates a matched control that has already been run.

That control — same 14,237 gauges, all 229 inits, 38,224,428 Brier pairs — is the
evidence for what the split costs and buys:

| RP2 | gauge RP both sides | model RP on the forecast |
|---|---|---|
| mean forecast p | 1.6867% | 1.3826% |
| share in the 100% bin | 0.769% | 0.422% |
| **that bin verifies** | **18.25%** | **10.54%** |
| reliability (lower better) | 0.007973 | 0.006723 |
| RES_within, debiased | 0.001482 | 0.001188 (-19.8%) |
| BSS | -0.6914 | -0.6025 |

Also worth recording against the Brier work done earlier today: **the flat reliability
curve is a consequence of this split, not a new finding.** Under gauge thresholds the
curve is monotone to 18.25%; under the split it climbs to bin 3 and goes flat at ~10%.
That was measured on 2026-12-03.

**Resolution:** Option 1. The app already carried a full "dual-threshold design"
section in the Overview — motivation, implementation, the categories table — so the
gap was never the mechanism, only what the scores then MEAN.

Added a "What the categorical scores then mean" subsection to
`src/components/OverviewTab.tsx`: a hit says the forecast placed the event at the same
rarity in its own terms as the river reached in its own; POD, FAR, CSI, HSS and MCC
are therefore agreement on rarity and must not be quoted as hit rates for a flood
warning; and the 18.3% -> 10.5% figure above, attributed to the global every-day run,
to show the size of the gap rather than assert it. Lint, tsc and 407 tests pass.

Nothing computational changed.

---

### A5. HSS and MCC move with the uploaded window length

- [x] Resolved — 2026-12-07, option 1 (was already half-done)

**Where** `src/lib/metrics/hss.ts`, `src/lib/metrics/mcc.ts`. The effect is already
measured and written down at `src/lib/metrics/csi.ts:11-13`.

**What the literature says** Both are chance-corrected against the marginals of the
verification sample, which is assumed fixed. Here the sample is an event window
whose length the user chooses.

**Measured** Holding forecast performance fixed and adding quiet days, a forecast
that is systematically one category low goes from **-0.33 to +0.41** on MCC and
**-0.29 to +0.40** on HSS — both verdicts reverse, on the same 60 scored timesteps.
CSI does not move at all, which is why it is reported beside them.

The -0.50 → +0.35 previously recorded here came from a scratch script that no longer
exists, so it could not be checked. Re-measured 2026-12-07 against the real
`computeMcc`/`computeHss`/`computeCsi`: same phenomenon, same sign reversal, different
endpoints, because the construction behind the old figure is unrecoverable. The
replacement is pinned, so this cannot go stale again.

**Options**
1. Keep all three, add a UI note that HSS and MCC are window-dependent and CSI is not.
2. Fix the scored window to a defined span around the event so the marginals stop
   being user-controlled.
3. Demote HSS and MCC out of the headline table, keep CSI and the threshold scores.

**Resolution:** Option 1 — but the UI note it asks for already existed. The Overview's
"MCC and HSS" section already ended with "Never read them across events of different
window length", and "Event window limit" already cross-referenced it. What was missing
was evidence: the figure was unpinned, and wrong in its endpoints.

Done instead:
- `tests/lib/mccHssWindowAndK.test.ts` (new) pins the sweep — MCC and HSS monotone in
  the quiet-day count, CSI invariant by `toBe` rather than `toBeCloseTo`, since the
  claim is exactness and not approximation.
- `src/lib/metrics/csi.ts:11-13` figures corrected and pointed at that test.
- The Overview paragraph now carries both numbers instead of asserting "can reverse".

Option 2 was not taken. Fixing the scored window would make the marginals
app-controlled rather than user-controlled, which is a real improvement, but it would
silently rescore every event a user has already looked at, and the window is also the
thing the user is choosing deliberately when they upload a flood. The window stays
theirs; the scores that depend on it now say so.

---

### A6. The number of categories changes per event, so HSS and MCC are not comparable

- [x] Resolved — 2026-12-07, option 1 + option 3

**Where** `src/lib/metrics/contingency.ts:55` (`validCategories` caps the top
category at the event's observed maximum RP).

**What the literature says** Multi-category HSS and MCC both depend on K, the number
of categories. An event that reached RP5 gives K=3; one that reached RP50 gives K=6.
The two numbers are on different scales.

**Why it matters here** Nothing in the app said so, and the natural thing a user does
is compare the MCC of one event against another. This was the most invisible item on
the list.

**Measured 2026-12-07** (`tests/lib/mccHssWindowAndK.test.ts`). One fixed failure mode
— every timestep exactly one category low — with total scored timesteps held at 720,
scored at each K the app can produce:

| event RP | 2 | 5 | 10 | 25 | 50 | 100 |
|---|---|---|---|---|---|---|
| K | 2 | 3 | 4 | 5 | 6 | 7 |
| MCC | 0.0000 | 0.1291 | 0.1925 | 0.2261 | 0.2469 | 0.2609 |
| HSS | 0.0000 | 0.1111 | 0.1818 | 0.2195 | 0.2424 | 0.2577 |

The direction is the dangerous part: **the rarer the event, the better the identical
failure scores.** The chance correction causes it — random guessing is harder with
more categories, so beating chance counts for more — and it is not a defect in the
metric, which is behaving as defined. It is a defect in comparing across events, and
it biases exactly the comparison a user most wants to make: did the model do better on
the big flood than the small one?

**Options**
1. Show K beside HSS and MCC and state that they are not comparable across events.
2. Fix K across all events by always using the full RP ladder — changes every value
   and puts empty categories in the matrix.
3. Report HSS and MCC only within an event, and use the threshold scores for any
   cross-event comparison.

**Resolution:** Options 1 and 3 together — 1 is how 3 gets enforced, since the app
cannot stop a user comparing two screenshots.

- `MetricsTab` now derives `categoryCount` from `app.eventReturnPeriod` and prints it
  in the plot subtitle ("— 4 categories") so the number is on the figure itself, not
  only in prose.
- The note under the plot says to read the scores down the lead axis only, that the
  count is set by the event's own peak, that both scores rise with it at identical
  forecast error, and that CSI is the one to carry between events.
- The Overview's "MCC and HSS" section gained the measured ladder and the conclusion:
  comparing these between events ranks the events, not the forecasts.

Option 2 was rejected. Fixing K to the full ladder would put structurally empty rows
in every matrix below RP100 — categories the event could not have reached — and a
chance-corrected score over categories that cannot occur is not more comparable, just
uniformly deflated by a different amount per event. It trades a visible incomparability
for an invisible one.

**Durability** Structural. K depends on the observed peak and the RP ladder, neither of
which is a property of the model, so this survives the model change the metric set is
being chosen for.

---

## Group B — this project's own code

### B1. The spread-ratio map layer still targets 1.0, while the overview panel targets 0.990

- [x] Resolved — 2026-12-04, fixed

**Where** `geoglows-forecast-eval/webapp/gauge_map.html:502-506` — the layer is
defined with `mid: 1` and the note reads "One is a well-dispersed ensemble".
The overview panel at the same file `:1764-1766` already has it right: "The dashed
line is 0.99, not 1 … targets √(m/(m+1)) = 0.990, not 1.000 (Fortin et al. 2014)."

**What the literature says** Fortin et al. (2014) — for a reliable M-member ensemble
the expected squared error of the ensemble mean is `σ²(1 + 1/M)`, so the ratio of
spread to that error converges to `sqrt(M/(M+1))`, which is 0.990 at M=51, not 1.000.

**Why it matters** The layer is a diverging scale centred on its midpoint, so a
perfectly calibrated ensemble currently renders as very slightly over-confident
everywhere. The computation is correct; only the target and the note are stale.

**Options**
1. Set `mid: 0.990` and reword the note to match the overview panel. Two lines.
2. Leave the midpoint, reword the note only.

**Resolution:** Option 1, applied 2026-12-04 in
`geoglows-forecast-eval/webapp/gauge_map.html:503-504`. `mid` is now `0.99` and the
note states the neutral point and why. `mid` is consumed only at `:637` as the
centre of the diverging ramp (`half = max(hi - mid, mid - lo)`, now 1.01 instead of
1.00) and at `:849` as the legend's centre tick, so nothing else changed. The
computation was always correct; only the target and the wording were stale.

---

### B2. The grid run reimplements CRPS, and the README's parity claim does not cover it

- [x] Resolved — 2026-12-04, README fixed; tripwire deliberately not built

Investigated 2026-12-04. This is bigger than "fair CRPS has no app equivalent", which
is how it was first written.

**What was found**

1. **The grid run does not use the vendored app code at all.** `s5c_score_grid.py`
   has its own vectorised `crps_batch` (`:83-103`) and imports nothing from
   `vendor/`. Only `s5_assemble.py`, `s5_score.py`, `s5h_rps_timing_tolerance.py` and
   `s6_rollup.py` go through `score.ts`. So the **event** run honours the rule and the
   **grid** run does not — and the grid run is where every "All days" layer on the
   map comes from.
2. **The reimplementation is faithful.** Verified numerically against the app's
   brute-force double sum: max absolute difference **4.3e-14 at m=11 and 8.5e-14 at
   m=51**, i.e. floating point. `crps_batch` uses the sorted-order identity to get
   O(m log m) instead of O(m²), and its docstring says why. Nothing is wrong with the
   numbers today — but there is no `sync.sh` equivalent watching it, so drift would
   be silent.
3. **The claim that needs narrowing is in the top-level `README.md`**, not
   `vendor/README.md`: *"every metric here is computed by the app's own `src/lib`,
   vendored under `vendor/evax-lib` so a batch number and an app number are the same
   number."* True of the event run, not of the grid run.
**Not about the divisor.** Nothing here divides by the wrong number — see B3, which
was split out of this item because the two were confusing each other. This item would
read the same if CRPS had never come up: it is about documentation describing code
that does something else, and about there being no tripwire if the two drift.

**Options**
1. Narrow the top-level README claim to say which stages use the vendored code, and
   add a parity test pinning `crps_batch` against the vendored TS on a fixture so the
   two cannot drift silently. *(Recommended — it is the honest description plus the
   guard that makes it stay true.)*
2. Narrow the README wording only, no test.
3. Make the grid run call `score.ts` — already considered and rejected on performance
   grounds in `crps_batch`'s own docstring; 350,000 sorts per init date over 229 dates.

**Resolution:** Option 2, applied 2026-12-04 to `geoglows-forecast-eval/README.md:19-22`.
The blanket claim is replaced by a table naming which stages use `score.ts` over the
vendored code (event run) and which have their own numpy (grid run), with the measured
agreement quoted and a line saying `vendor/sync.sh` does not watch the numpy side.

**Still open from this item:** the parity test was NOT written. The README now tells
the reader the agreement is unguarded, which is honest, but nothing enforces it. If a
guard is wanted later it is a fixture of ensembles run through both implementations
with an equality assertion; the throwaway check used here was
`scratchpad/crps_parity.py` and can be lifted into a real test.

---

### B3. The fair CRPS estimator is computed and served, but never displayed

- [x] Resolved — 2026-12-04, surfaced on the page

Split out of B2 on 2026-12-04. **Nothing is wrong today.** Both estimators are
computed correctly; this is a question of which one the page shows, and when the
distinction starts to matter.

**The two estimators** CRPS subtracts the ensemble's own spread from its distance to
the truth. The spread is the average distance between pairs of members, and the only
difference is the denominator:

| | divides the pair sum by | counts |
|---|---|---|
| standard | `m²` | every ordered pair, including each member against itself |
| fair | `m(m-1)` | only pairs of two different members |

The `m` self-pairs are all zero distance, so including them makes the estimated spread
too small. Spread is subtracted, so the standard estimator reports a score that is too
HIGH — the forecast looks worse than it is — by a margin of roughly `1/m`.

**Measured** on lognormal draws, fair CRPS comes out **3.1% below standard at m=51 and
7.3% below at m=11**.

**When it matters** Only when comparing ensembles of DIFFERENT sizes. For one
51-member run reported on its own, the standard estimator is the conventional choice
and nothing is gained by switching. But the planned 11-member reforecasts would carry
a ~4-point handicap against the 51-member operational run that is purely ensemble
size and nothing to do with forecast quality.

**Where** `crps_batch` (`s5c_score_grid.py:83-103`) returns both. `serve_map.py:546,549`
aggregates `crps_fair` and `crpss_fair` and sends them to the browser.
`webapp/gauge_map.html` never renders either — so the columns are computed, shipped,
and invisible.

**Options**
1. Surface `crps_fair` / `crpss_fair` on the page beside the standard pair, with a
   line saying which to use when. *(Recommended if the reforecast comparison is still
   planned.)*
2. Leave them computed and unrendered until the reforecasts actually exist, then
   surface them.
3. Drop the columns. **Only if the reforecast comparison is abandoned** — otherwise
   this removes the one thing that makes 11 and 51 members comparable.

**Resolution:** Option 1, applied 2026-12-04 in
`geoglows-forecast-eval/webapp/gauge_map.html`. The "Skill by lead day" panel now
draws a third line, `CRPSS, pooled (fair)`, from the `crpss_fair` column
`serve_map.py:549` was already sending, and a caption under it explains the
self-pair bias, quotes 3.1% at 51 members and 7.3% at 11, and says to read the
standard line for a single run and the fair line only when ensemble sizes differ.

Page-only change: `crps_fair` already existed in the by-lead rollup, so no stage was
re-run and no parquet changed. It is NOT available per gauge — `s9_gauge_map.py`
carries no `grid_crps_fair` — so there is no fair map layer, only the overview panel.
Adding one would mean a new column in s9 and a re-run.
