# Scrambled Brains: technical report (draft, 2026-12-25)

> Draft. The preregistered runs are finished: all 100 primary rides, the secondary design and the replays for prediction 3. Sources: Track A numbers from the confirmatory rides are computed from fly-brain's result files by `tools/track_a_stats.py`; every other number is from `fly-brain/docs/CURRENT_NUMBERS.md` and the result files it names. That ledger's text stops at 30 rides (2026-11-16).

## Abstract

The preregistered runs are complete, and all five predictions have an outcome: prediction 2 holds, predictions 1, 3 and 4 fail, and prediction 5's condition is not met (section 3.5).

We ask how much of the measured wiring a fixed-weight spiking model of the whole fly central nervous system needs before a decoder stops learning a closed-loop task. The model is the Shiu et al. leaky integrate-and-fire model on the male CNS v1.0 connectome, which has 166,700 neurons. The task is to ride a simulated bicycle for 15 s below its self-stable speed, with side gusts. We degrade the wiring along a ladder of seven rungs. R0 is the real wiring and R5 has uniformly random targets. Three tracks test each rung:

- **Track A:** closed-loop riding.
- **Track B:** decoder-free predictions of published behaviours.
- **Track C:** how well roll rate can be decoded from recorded neurons.

The plan was fixed by the tag `prereg-v1` on 2026-11-09.

All 100 primary rides are done, each with 60 generations on the GPU. The primary outcome is the median last-generation riding time, over 5 rides for R0 and 15 for each of R1 to R3:

| Speed | R0 | R1 | R2 | R3 |
|---|---|---|---|---|
| 4.5 m/s | 12.45 s | 11.72 s | 11.41 s | 11.66 s |
| 4.0 m/s | 9.82 s | 9.75 s | 8.71 s | 9.37 s |

The largest loss against R0 is 11% (R2 at 4.0 m/s). All six descriptive 95% intervals of the difference from R0 include zero. R3.5, R4 and R5 each got one ride (draw 1, CEM seed 211, 4.5 m/s, at their closed-loop scale, on the CPU): 2.71, 2.96 and 4.34 s. That is below the 5.7 s that the bike rides with no steering.

- **Prediction 1 fails.** R1 and R2 stay within one seed-SD of R0 at 4.0 m/s, but not at 4.5 m/s (0.73 and 1.04 s below R0, against an SD of 0.64 s).
- **Prediction 2 holds.** R3 loses 6% at 4.5 m/s and 5% at 4.0 m/s, under the 30% bound. R3.5 rides 22% of R0's time, under the 70% bound.
- **Prediction 3 fails.** With a readout screened on its own brain, R4 rides 8.51 s in replay, longer than the 6.87 s median of random-32 readouts on R0.
- **Prediction 4 failed** in the pre-tag pilot: R5 passes the pre-test at scale 2.0.
- **Prediction 5's condition is not met.** R4 rides 2.96 s with the primary readout, below the 11.81 s threshold. This does not show that riding is a valid acceptance test.

The Track B confirmatory scores are finished: R1 scores 0.682, R2 0.993, R3 1.000, and every rung from R3.5 up scores 0.000 to 0.056.

The confirmatory Track C run is finished on all 13 confirmatory brains (one replay each, seed 211, 4.5 m/s). At the descending-neuron site, 2 or 3 neurons in screen order reach 90% of the site's roll-rate R² on R0 to R3, and 14 to 19 on R3.5, R4 and R5. Simulated jGCaMP8m keeps 35 to 60% of the spike R² at the descending site on R0 to R3 at 30 Hz (20 to 40% at the wing-motor site). On R0 to R3, a 10 µm probe centred on DNp20_R keeps about two thirds of its on-target median R² at a 10 µm miss and almost none at 25 µm; on R3.5 to R5 it carries almost nothing even on target. Track C has no preregistered prediction.

With the fixed readout, riding survives when cell-type wiring is kept and collapses when only input statistics are kept. The readout was chosen on the real wiring, and R4 rides longer with its own screened readout. So R4's collapse does not mean that its usable signal is gone; part of it comes from the fixed readout.

## 1. Introduction

### 1.1 The question

Connectome-based models of the fly brain are built on measured wiring. That wiring contains errors. Synapse counts are noisy. Transmitter identity is predicted, not measured, for most neurons. It is not known how many such errors a whole-brain model can absorb before it stops working as a brain.

The preregistered question (`docs/PREREGISTRATION.md`, section 1) is this. On a closed-loop task that the body cannot solve by itself, how much of the measured wiring does a fixed-weight spiking model of the whole fly CNS need before a decoder stops learning the task? The decoder is learned on a fixed list of descending and motor cell types. A secondary version uses neurons screened on that brain.

There is also a secondary question. Do the same perturbations break the model's decoder-free predictions, and its decodability?

### 1.2 System and ladder in brief

The model is the Shiu et al. 2024 leaky integrate-and-fire model on the male CNS v1.0 connectome (166,700 neurons), driven by a simulated road bicycle through 789 sensory neurons (section 2.1). The task matters because the bike cannot do it on its own: with no steering it rides 3.5 s at 4.0 m/s and 5.7 s at 4.5 m/s (16 riders). On the real wiring, the balance-gate pilots before the tag learned to ride 9.6 to 11.8 s at 4.0 m/s and 11.9 to 13.7 s at 4.5 m/s (jobs 37491 to 37494).

The wiring ladder (section 2.2) goes from R0 (real wiring) through R1 (transmitter errors at the measured rate), R2 (synapse-count jitter) and R3 (targets redrawn within cell type and side) to R3.5, R4 and R5, which keep only degree and sign statistics. R1 and R2 model errors of the size the measured data may contain. The preregistered expectation is a transition between R3 and R3.5 (prediction 2). Because rescrambled brains fire far less at the same synaptic scale, each rung is gated by a transmission pre-test, and R3.5, R4 and R5 ride at their own closed-loop scale (section 2.3).

### 1.4 Why three tracks

Track A alone cannot settle the question, for two reasons.

**The primary readout favours R0.** It is a hand-picked list of 42 cell types (35 descending, 7 motor; 112 neurons on R0), plus one lane signal. The list was chosen on the real wiring, and the same names are read on every rung, whatever those neurons now receive. A rung that loses riding time is therefore not evidence by itself that the rung has no usable signal anywhere (preregistration section 5). A secondary readout, screened on each brain, is there for that question.

**A learned decoder might compensate for bad wiring.** Prediction 5 covers this case. Suppose R4, at its own scale, rides as well as R0 with the primary readout. Then closed-loop riding is not a valid acceptance test, and Track B becomes the headline result.

The three tracks therefore ask different things of the same brains:

- **Track A, closed-loop riding (section 5).** Can a decoder learn to ride on this brain? The search uses the cross-entropy method from a blank decoder: 48 riders × 15 s per generation, 60 generations, CEM seeds 211 to 215. It runs at 4.0 and 4.5 m/s. The outcome is the last-generation mean riding time, taken as a median over a rung's runs.
- **Track B, decoder-free predictions (section 6).** Does the brain still reproduce known behaviours with no learned decoder? There are six scored rows from published work and two controls (`docs/track_b_predictions.csv`):
  - Four feeding rows read MN9: the sugar response, bitter suppression, Ir94e suppression, and dose-response.
  - Two escape rows drive LPLC2 + LC4 and read the giant fiber DNp01 in one row, and DNp02 and DNp11 in the other.

  A row passes on a brain if its difference has the expected sign and is at least half as large as on the real wiring at scale 0.47.
- **Track C, decodability (section 7).** How many recorded neurons are needed to decode roll rate? Ridge regression maps spike counts in 100 ms bins to roll rate. N90 is the number of neurons needed to reach 90% of the R² that all the neurons of a site give together. There are two sites: brain descending neurons and nerve-cord wing-motor neurons. Neurons are added in screen order or in random order.

### 1.5 Status of this draft

The plan was tagged `prereg-v1` on 2026-11-09, before the first confirmatory Track A ride. Everything run before the tag is a pilot and is reported as one (preregistration section 9).

Pilot rides on draws 1 and 2 began on 2026-11-05. The riding predictions are therefore informed by pilot data, not blind. The confirmatory runs use rewiring draws 3 to 5 for R1 to R3 and CEM seeds 211 to 215, which no pilot used. R3.5, R4 and R5 ride draw 1, which the pilots used. So predictions 3 and 5, and the R3.5 clause of prediction 2, are not tested on a new draw.

One pilot already went against a prediction. Prediction 4, that R5 fails the pre-test at every scale, was contradicted before the tag: R5 passed weakly at 2.0. The pass gave 7 and 8 lateralised outputs against a null maximum of 4. The prediction was left as written. Since the tag, section 10 has one entry (2026-11-15), which fixed the open Track C points before any confirmatory Track C data was recorded; it changes no prediction.

As of 2026-12-25, these parts are done:

- **Confirmatory pre-test** on draws 3 to 5 (job 38261). Eight draws pass. R2 draw 3 fails on the null only and is ridden anyway, as preregistered.
- **All 100 primary rides**: R0 and the nine R1 to R3 draws, at 4.5 and 4.0 m/s, CEM seeds 211 to 215 (jobs 38263 to 39540; every job id is in Appendix A).
- **Held-out replays** of all 100 rides, four conditions each.
- **The secondary design**: 38 rides (jobs 39545 to 40859), and prediction 3's four replays (jobs 40944 to 40950).
- **The single rides of R3.5, R4 and R5** (jobs 38371 to 38373, CPU).
- **The Track B confirmatory runs** (jobs 38414 to 38429).

Track C has a pilot (job 38185, R0 to R3) and a confirmatory run on all 13 confirmatory brains (jobs 38854 to 38893, section 4.3).

The queue ran one job at a time, as a relay. An exploratory follow-up outside the preregistered test has started (section 5.3).

## 2. Methods

This section restates the confirmatory plan fixed by the git tag `prereg-v1` (2026-11-09), sections 2 to 8 of `docs/PREREGISTRATION.md`. Run details and job ids come from the fly-brain ledger `docs/CURRENT_NUMBERS.md`. Anything run before the tag is a pilot and is labelled as one. The preregistration's deviations section (section 10) has one entry (2026-11-15), on Track C only; see section 5.4.

### 2.1 System

**Connectome.** We use male CNS v1.0 (Janelia FlyEM, Cambridge, Google; CC BY 4.0). It has 166,700 neurons, 25,582,938 connections and 124,177,616 synapses (fly-brain `brain/connectome.py`).

**Neuron model.** We use the Shiu et al. 2024 leaky integrate-and-fire model. It has one free parameter, `w_syn` = 0.275 mV, multiplied by a global synapse scale. Scale 1.0 is Shiu's value. The male CNS is calibrated at 0.47, giving `w_syn` 0.129 mV (`runs/calibrate_wsyn.py`, `results/calibrate_wsyn.json`, job 36539). Our simulator matches Brian2 spike for spike: 2,101 spikes over 100 ms in a 500-neuron network (`tests/test_brian2.py`). That test last passed on 2026-10-29 on the login VM.

**Body.** The body is a road bicycle (Whipple model). Its matrices match Meijaard et al. 2007 to within 1e-8. With a 70 kg rider the bike is self-stable from 4.70 to 7.74 m/s. The brain receives VS/HS optic flow, halteres, Johnston's organ and front-leg proprioceptors through 789 driven sensory neurons (fly-brain `bike/`).

**Task.**
- The fly rides for 15 s at a held speed below the self-stable range.
- Side gusts of 5 N·m push the bike.
- A run ends at a fall or when the bike leaves the road (|y| > 3.5 m).
- Pedal power is fixed to hold the speed: 23.1 W at 4.0 m/s and 29.6 W at 4.5 m/s, as in the balance gate (jobs 37491 to 37494). The brake is off.
- "Riding time" is the time until a fall or leaving the road (`upright_mean` in `cem.json` "history").

**Hands-off floor.** This is a replay with no steering, 16 riders × 15 s, seed 201, run on the login VM's CPU (no job id):
- 4.0 m/s: 3.5 s (`results/gate/v4.0_s201/handsoff_trace.json`).
- 4.5 m/s: 5.7 s (`results/gate/v4.5_s201/handsoff_trace.json`).

### 2.2 The wiring ladder

Every rung is generated by fly-brain `brain/variants.py`. The seed is the rewiring draw.

| Rung | What it changes | What it keeps |
|---|---|---|
| R0 | nothing (real wiring) | everything |
| R1 | relabels 6% of neurons to another transmitter, drawn by frequency; the sign flips only where the class (chloride vs. other) changes | wiring; 94% per-neuron transmitter accuracy, after Eckstein et al. 2024 |
| R2 | multiplies each synapse count by a lognormal factor, median 1, sigma = ln 1.25 | wiring, signs, degrees |
| R3 | redraws each target within the same (cell type, side) | the (type, side) synapse matrix; out-degree, output synapses, signs |
| R3.5 | permutes targets among connections of equal sign and synapse count | in-degree, incoming synapse total, excitatory/inhibitory input mix, and everything the sender keeps |
| R4 | permutes all targets | in-degree, out-degree, output synapses, signs |
| R5 | draws targets uniformly | out-degree, output synapses, signs |

Draw 1 of each rung was generated on 2026-11-02 (ledger, "The wiring ladder"):
- **R1:** 9,907 neurons relabelled (5.9%) and 8,584 changed sign (5.1%). The inhibitory share of synapses goes from 38.4% to 40.2%.
- **R2:** 127,344,656 synapses (+2.6%).
- **R3:** keeps 39.4% of the original connections.
- **R3.5:** keeps 0.6%.
- **R4:** keeps 0.58%.
- **R5:** keeps 0.27%.

**Model-side rung.** This rung moves R0's neuron model instead of its wiring. Each of six variants changes one parameter by ±10%: the synaptic scale, the membrane time constant or the synaptic time constant. It puts wiring error next to neuron-model error of the same size.

### 2.3 Transmission pre-test (gate for Track A)

The pre-test is fly-brain `runs/pretest.py`.

**Procedure.**
- The bike is held upright at 4.5 m/s with every sense at cruise rate.
- Half the brains get +30 Hz on the left VS (or haltere) inputs; the other half get it on the right.
- Each brain runs a 300 ms warm-up, then 1 s.
- There are 8 brains per cell, and 30 for the confirmatory run.

**Pass rule.** A rung passes at synapse scale s if both conditions hold:
- (a) The number of descending and motor neurons with |z| > 3 between left and right brains exceeds the largest value over the balanced relabellings. With 8 brains the null is all 18 relabellings. With 30 brains it is 1,000 drawn at random from the 19.3 million that exist (`--null-splits`). This must hold for both VS and haltere drive.
- (b) The network rate outside the driven neurons is within 2× of R0's rate at 0.47 (21,500 spikes/s), so between 10,750 and 43,000.

**Scales tried.** In order: 0.47, 0.6, 0.8, 1.0, 1.5 and 2.0. When a rung brackets the rate window between two ladder scales, the interval is bisected up to three times.

**Closed-loop riding scale.** The upright gate under-drives the network. In R4's pilot, the first 0.6 s of riding multiplied its rate by 10 to 22 at scales 1.0 to 1.3 (ledger, "R4 in closed loop"). So each rung's riding scale is set in closed loop:
- The reference replay is the balance gate's decoder `results/ride_slow_mu.json`, replayed on that brain (`ride-rung.sbatch` with `GENS=0`, then `tools/replay_rate.py`).
- From the scales run upright, the rung rides at the one whose rate over the first 0.6 s of that replay is closest in ratio to R0's 23,400 spikes/s (smallest |log(rate / 23,400)|). That rate must also be within 2× of R0's.
- R1, R2 and R3 are not rescaled. They ride at 0.47 on every draw.
- A rung that fails the upright gate at every scale gets one confirmatory Track A seed at this closed-loop scale.
- A rung with no scale inside the closed-loop window gets no ride.

**Status of the pre-tests.**

| Run | When | Result | Source |
|---|---|---|---|
| Draw 1, 30 brains per cell (pilot) | before the tag | R0 to R3 pass at 0.47. R3.5 fails at all nine scales run (0.47 to 2.0). R4 fails at every scale from 0.47 to 1.6. R5 passes at 2.0 only, with 7 and 8 lateralised outputs against a null maximum of 4. | jobs 37927, 37928, 37936, 37937, 37940 to 37942, 37947 |
| Confirmatory draws 3 to 5, 30 brains, scale 0.47 | 2026-11-09, after the tag | Every R1 and R3 draw passes. R2 draw 4 and R2 draw 5 pass. R2 draw 3 fails on the null only: 21 and 20 outputs against null maxima of 155 and 160. As preregistered, it is ridden anyway and enters the medians. | job 38261 |
| Closed-loop scale of R3.5 and R5 | after the tag | First-0.6 s rates against R0's 23,388 spikes/s: R3.5 20,763 at 0.47 (0.89×); R5 37,752 at 2.0 (1.61×). By the rule, R3.5 rides at 0.47, R5 at 2.0 and R4 at 1.2 (from its pilot, 1.66 to 1.68×). No bisection was needed. | jobs 38363 to 38368 |

### 2.4 Track A: closed-loop riding

**Speeds and criterion.**
- Rides run at 4.0 and 4.5 m/s.
- The criterion is the mean riding time over the 48 riders of the last generation, together with the fraction riding the full 15 s.

**Search.**
- The search is the cross-entropy method (CEM), starting from a blank decoder.
- Each generation has 48 riders × 15 s, an elite of 25% and sigma0 as in the balance gate.
- Each search runs 60 generations (`GENS=60`).
- Jobs are capped at 340 min. A run stopped by the cap is resumed until generation 60, and the resumed segment reseeds the search.
- CEM seeds 211 to 215 are used, the same on every rung. No pilot used them.
- All runs are on the GPU. A run that has to use the CPU is reported as such and still counts.

**Primary readout.** This was decided on 2026-11-09 (preregistration section 9a, point 5).
- It is the balance gate's hand-picked list of 42 cell types: 35 descending and 7 motor, 112 neurons on R0.
- It adds one lane signal: a matched filter over the list's neurons, weighted by that brain's own HS probe, with 300 ms smoothing (`ride-rung.sbatch`).
- The same names are read on every rung. The list was chosen on the real wiring, so it favours R0.
- It was chosen after pilot rides on rewiring draws 1 and 2, so the riding predictions are informed by pilot data, not blind.

**Secondary readout.**
- Each brain gets its own passenger screen (`runs/screen.py --brain`).
- The decoder reads the 32 descending neurons ranked highest by roll-rate correlation, plus up to 12 descending (type, side) groups picked by that brain's HS probe (those with |z| ≥ 3). These go through its matched filter with 300 ms smoothing (`ride-readout.sbatch ... topk 32`, `LANE_K=12`).
- Random-32 draws its 32 neurons at random from the same pool and uses the same lane channel.
- `bypass` reads the 10 sense populations directly and serves as a ceiling.
- On R0's pilot, top-32 plus lane did not hold the lane. Its results are read as a floor, and only prediction 3 uses it.

**Primary design (100 rides).**
- R0: 5 CEM seeds × 2 speeds.
- R1, R2 and R3: each with rewiring draws 3, 4 and 5 × 5 CEM seeds × 2 speeds.

**Secondary design (about 40 rides, after the primary design; 4.5 m/s unless stated).**
- Top-32 plus lane on R0 (5 seeds), on R1 to R3 (draws 3 to 5, seed 211) and on R4 (draw 1, seed 211, scale 1.2).
- Random-32 plus lane on R0 (`READOUT_SEED` 0, 1 and 2; seed 211).
- Bypass on R0 (seed 211, both speeds).
- The six model-side variants with the primary readout (seeds 211 to 213).

**Single rides.** R3.5, R4 and R5 each get one ride: primary readout, draw 1, seed 211, 4.5 m/s, at the closed-loop scale. R5 passes the upright gate at 2.0 only, weakly, and is treated like the rungs that fail it.

**Primary outcome and statistics.**
- The primary outcome per rung and speed is the last-generation mean riding time, as a median over the rung's runs: 5 for R0 and 15 for each of R1 to R3.
- Every run's value and final lane-filter gain are reported. No stall criterion is applied and no run is excluded (section 9a, point 8).
- The CI against R0 is descriptive. It uses 10,000 bootstrap replicates with RNG seed 0. Each replicate resamples the 5 CEM seeds once, shared by all rungs and speeds. Independently, it resamples each rung's 3 draws once.
- The statistic is median(rung) − median(R0), in seconds, with a 95% percentile interval.
- Secondary outcomes are the finish fraction and the generations needed to reach half of R0's final riding time ("never" at generation 60).

**Held-out tests (descriptive).** Each primary run's final mean decoder (CEM mu) is replayed under conditions not used in the search and not used by any prediction:
- unseen gust seeds 301 and 302;
- the training speed ±0.5 m/s, with the pedal bias reset to hold the test speed.

These replays use `tools/heldout.py` and `heldout.sbatch`, with 48 riders and 15 s. The speed conditions reuse replay seed 301.

**Status.** All 100 primary rides ran on the GPU to 60 generations, and all have their held-out replays. The 38 secondary rides are also done, on the GPU. The single rides of R3.5, R4 and R5 ran on the CPU (jobs 38371 to 38373) because the GPUs were taken. Results are in section 3.

### 2.5 Track B: decoder-free predictions

**Rows.** The predictions are the rows of `docs/track_b_predictions.csv`. Each source was read for this purpose on 2026-11-09. Six rows are scored:

| Row | Stimulus | Readout | Comparison | Expected sign |
|---|---|---|---|---|
| sugar_mn9 | sugar GRNs (LB3b-d LB4b), both sides, 150 Hz | MN9 L+R spike rate | sugar vs no stimulus | + |
| bitter_suppression | sugar + bitter GRNs (LB1a-d), both sides, 150 Hz each | MN9 L+R | sugar+bitter vs sugar alone | − |
| ir94e_suppression | sugar + Ir94e GRNs (LB1e LB2a-c), both sides, 150 Hz each | MN9 L+R | sugar+Ir94e vs sugar alone | − |
| dose_response | sugar GRNs, both sides, at 20 Hz and at 100 Hz | MN9 L+R | 100 Hz vs 20 Hz | + |
| loom_gf | LPLC2 + LC4, both sides, 150 Hz | giant fiber DNp01 L+R | drive vs no stimulus | + |
| loom_dnp02_dnp11 | LPLC2 + LC4, both sides, 150 Hz | DNp02 and DNp11 | drive vs no stimulus | + |

Two control rows are reported and not scored. Both expect 0: bitter GRNs alone to MN9, and sugar GRNs to the giant fiber.

**Scoring rule.**
- A scored row passes on a brain if its difference has the expected sign and is at least half as large as on the real wiring at scale 0.47. This holds whatever scale the rung is scored at.
- A row without the expected sign on the real wiring passes on no brain.
- A rung's score is the fraction of scored rows passed. It is the mean over 100 draws for R1 and R2 and over 3 draws for the shuffles.
- Each rung is scored at its calibrated scale and at 0.47 (`runs/predictions.py`, `tools/track_b_score.py`).

Four choices were made after a pilot had been seen, so they are not blind:
- the half-of-R0 criterion;
- the choice of rows;
- the bilateral drive;
- dropping two rows that failed on the real wiring.

**Confirmatory run.**
- The run used `trackb-conf.sbatch` on the CPU (`results/track_b/confirmatory/`).
- R1 and R2 used draws 101 to 200. R3, R3.5, R4 and R5 used draws 3 to 5. These draws were picked before any run, so that no Track B pilot had used them.
- Every rung was scored at 0.47, and R4 also at 1.2 and R5 at 2.0.
- R0's reference is job 38414 and a one-draw test is job 38415. Jobs 38416 to 38429 ran the rest (218 brains, no failed draw).
- The preregistration states no numerical Track B prediction.

### 2.6 Track C: decodability

Ridge regression maps recorded spike counts to roll rate. Counts are in 100 ms bins, as in the replay exports.

**N90** is the number of neurons needed to reach 90% of the R² that all the neurons of a site give together. Each site uses its own R² (decided 2026-11-09, section 9a, point 9).
- Neurons are added in screen order, and in random order over all of the site's neurons, silent ones included.
- There are two sites: a brain descending-neuron site and a nerve-cord wing-motor site.

The preregistration also specifies:
- the same analysis from simulated jGCaMP8 dF/F at 30 and 10 Hz;
- R² against a probe's miss distance (0 to 50 µm) for probe radii of 10, 25 and 50 µm.

**What has run.** Only a pilot has run (2026-11-08, before the tag).
- It used R0 to R3 on draw 1, with one replay per brain of a final mean decoder (jobs 38178 to 38181).
- `tools/track_c.py` did the fit (job 38185, `results/track_c/<rung>.json`).
- It recorded 1,314 descending and 67 wing motor neurons, giving 7,200 samples per brain.
- It used five folds over riders and 20 random orders.

**Confirmatory run** (2026-11-15 and 16, after the tag). Preregistration section 10, entry 1 fixed the open points before the data existed: one replay per brain of the seed-211 decoder at 4.5 m/s on all 13 confirmatory brains, the off-road rule off, 10 ms counts summed to 100 ms, each brain's own screen order, the jGCaMP8 model (`tools/track_c_calcium.py`, kinetics and saturation fitted to Zhang et al. 2023, Extended Data Table 3) and the probe geometry (`tools/track_c_probe.py`, targets DNp20 and hg4 MN, left and right). Results are in section 4.3.

### 2.7 Preregistered predictions

These are the predictions of preregistration section 8, in substance.

1. **P1.** R1's and R2's primary outcome lies within one seed-SD of R0's at each speed. The seed-SD is the SD (n − 1) of R0's five last-generation means at that speed. P1 holds only if |median(rung) − median(R0)| ≤ SD for R1 and for R2 at both speeds. Each of the four comparisons is reported.
2. **P2.** At each speed, R3 loses under 30% of R0's riding time: 1 − median(R3)/median(R0) < 0.30. The transition lies between R3 and R3.5: at 4.5 m/s, R3.5's one ride is below 70% of R0's primary outcome. If R3.5 had no closed-loop scale, this clause would be reported as not tested.
3. **P3.** R4, recalibrated to its own passing scale, rides no better than random-32 on R0. The test replays the final mean decoder of R4's top-32 plus lane ride (48 riders, 15 s, off-road rule on, replay seed 201). It must ride no longer than the median of R0's random-32 plus lane replayed decoders (`READOUT_SEED` 0, 1 and 2) at 4.5 m/s. R4's primary-readout ride is reported next to it.
4. **P4.** R5 fails the pre-test at every scale.
5. **P5.** If R4's single ride at 4.5 m/s, at its own calibration, rides as well as R0 with the primary readout, then closed-loop riding is not a valid acceptance test and Track B becomes the headline result. "As well as R0" means at or above R0's primary outcome minus one seed-SD. If it does not, that does not show riding is valid, because the list was chosen on R0.

**Status.** All five have an outcome; section 3.5 gives them.
- P4: the pilot pre-test on draw 1, run before the tag, found R5 passing at 2.0. Before the tag it was decided to keep P4 as written and report it as failed (section 9a, point 4).
- R3.5, R4 and R5 are tested on draw 1, which the pilots used. So P3, P5 and the R3.5 clause of P2 are not tested on a new draw.

### 2.8 Compute

**Hardware.**
- Rides run on one Slurm node with three GPUs (A6000).
- After the node's Debian 13 upgrade on 2026-11-05, CUDA would not initialise. Jobs then ran on the CPU with a C kernel (`brain/lif_kernel.c`).
- CUDA worked again on 2026-11-08.
- A GPU ride takes about 5 h. R0 seed 211 reached 60 generations in 294 min (job 38263).
- GPU runs do not repeat exactly. `index_add_` sums in no fixed order, and CPU and GPU random streams differ. So each run is one sample, quoted with its job id.

**Queue.**
- The cluster's default QoS sets one running job per user (`MaxJobsPU=1`). Slurm does not enforce it.
- The queue had been holding 2 of the 3 GPUs while another user waited. On 2026-11-11 it was rebuilt to run one job at a time, as a relay: `tools/submit_serial.py --next --after 38272`, with `serial-next.sbatch`. Slurm holds one link and one relay at a time.
- Each pass works out what is left from results on disk. A ride stopped by the cap is queued again and resumes.
- The list held 225 links: 128 rides and 97 replays.
- The rides and their order are unchanged, so this is not a deviation from the preregistration.
- It roughly doubled the time left, to an estimated four weeks. The last primary ride finished on 2026-12-03 and the last secondary ride on 2026-12-11.

## 3. Results: Track A, riding

Track A asks whether a rewired brain can learn to ride the bike in closed loop. The criterion is the mean riding time over 48 riders in the last generation of a 60-generation cross-entropy search, together with the fraction of riders that ride the full 15 s (preregistration section 5). With no steering, the bike rides 3.5 s at 4.0 m/s and 5.7 s at 4.5 m/s. These hands-off floors come from 16 riders each (`results/gate/v4.*_s201/handsoff_trace.json`). Every ride in this section uses the hand-picked readout, the primary readout of section 5, unless stated otherwise.

### 3.1 Transmission pre-test and riding scale per rung

The pre-test (section 4) holds the bike upright and drives the left or right VS and haltere inputs. A rung passes at a given synapse scale if two things hold on both probes. First, its count of lateralised descending and motor neurons must exceed the null maximum. Second, its network rate must lie between 10,750 and 43,000 spikes/s.

Draw 1 was tested with 30 brains per cell before the tag (jobs 37927–37947; pilot, preregistration section 9):

| Rung | Outcome | Scale used for riding |
|---|---|---|
| R0 real wiring | pass at 0.47 (38 / 39 lateralised outputs, null max 11 / 5) | 0.47 |
| R1 transmitter errors | pass at 0.47 (35 / 31, null max 4 / 13) | 0.47 |
| R2 count jitter | pass at 0.47 (50 / 38, null max 8 / 6) | 0.47 |
| R3 type-preserving | pass at 0.47 (37 / 39, null max 5 / 4) | 0.47 |
| R3.5 strength-preserving | fail at all nine scales run (0.47 to 2.0) | 0.47 (closed loop) |
| R4 degree-preserving | fail at every scale run (0.47 to 1.6) | 1.2 (closed loop, from the pilot) |
| R5 random | pass at 2.0 only (7 / 8 outputs, null max 4 / 4); fail below | 2.0 (closed loop) |

The confirmatory draws 3 to 5 of R1, R2 and R3 were pre-tested at 0.47 with 30 brains after the tag (GPU, job 38261). Eight of the nine draws pass. R2 draw 3 fails on the null alone: its outputs are 21 / 20 against null maxima of 155 / 160. Section 5 says such a draw is ridden anyway, reported, and kept in the medians.

Section 4 sets the riding scale of R3.5 and R5 in closed loop. The scale chosen is the one whose network rate over the first 0.6 s of the reference replay is closest to R0's 23,388 spikes/s (jobs 38363–38368):
- R3.5 rides at 0.47, at 0.89 of R0's rate.
- R5 rides at 2.0, at 1.61 of R0's rate.
- R4 keeps the pilot's 1.2 (1.66–1.68 of R0's rate; job 37944, ride job 37945).

No bisection was needed.

### 3.2 Pilots (before the 9 November tag; not confirmatory)

The pilots used the hand-picked readout at 4.5 m/s. They ran on rewiring draws 1 and 2 with CEM seeds 201 to 203, mostly on the CPU. They do not test any prediction, because their draws and seeds are not the preregistered ones (section 9).

Last-generation riding time (`CURRENT_NUMBERS.md`, "Pilot rides on rewired brains"):

| Rung | Searches (last generation, finishing) | Jobs |
|---|---|---|
| R0 | 13.71 s (77%), 11.89 s (52%), 10.91 s (40%); three-seed mean 12.17 s, SD 1.42 s | 37492, 37494, 38124 |
| R1 | draw 1: 7.01 s (8%) and 12.27 s (56%); draw 2: 11.75 s (40%) | 38038, 38108, 38107 |
| R2 | draw 1: 13.42 s (69%) and 13.46 s (75%); draw 2: 11.96 s (44%) | 38039, 38125, 38135 |
| R3 | draw 1: 11.48 s (42%) and 11.14 s (52%); draw 2: 8.53 s (10%) and 10.89 s (40%) | 37938–38043, 37948–37953, 38134, 38154 |
| R4 at 1.2 | 1.69 s at generation 24, 0% finishing; cancelled after 25 generations | 37945 |

**Stalled searches.** Two of the 13 finished hand-picked-readout searches stalled:
- R1 draw 1, seed 201: 7.01 s.
- R3 draw 2, seed 201: 8.53 s.

Both ended with a lane-filter gain near zero (+0.011 and +0.003). The other eleven ended between −0.087 and −0.194, and rode 10.89 to 13.71 s. On each of these two draws, the other CEM seed used the same brain with a byte-identical lane filter and operating point, and rode 2.4 to 5.3 s longer. For R1 draw 1 the low value belongs to the search, not the draw. For R3 draw 2, this one further seed suggests a second stalled search rather than a worse draw.

Replays without the off-road rule show the same pattern for both stalled decoders. The riders stay upright: 47 of 48 and 48 of 48. Most drift off the road to one side: 35 and 32 riders end more than 3.5 m from the center line. In short, these decoders keep the bike balanced but do not hold the lane.

Every other pilot is within one three-seed SD of R0.

**R4.** R4 did not learn to ride. Its riding time stayed below the hands-off floor, and no rider finished.

### 3.3 Confirmatory rides

All 100 primary rides are done: 60 generations each, on the GPU, CEM seeds 211 to 215. Every value below is a last-generation mean riding time in seconds, over 48 riders. Appendix A lists every ride with its job, finish fraction and lane-filter gain. No run is excluded and no stall criterion is applied (preregistration section 9a, point 8).

| Speed (m/s) | Rung | Draw | Seed 211 | Seed 212 | Seed 213 | Seed 214 | Seed 215 | Median |
|---|---|---|---|---|---|---|---|---|
| 4.5 | R0 | — | 12.79 | 12.45 | 11.88 | 12.91 | 11.38 | 12.45 |
| 4.5 | R1 | 3 | 14.65 | 12.38 | 14.12 | 13.63 | 11.72 | 13.63 |
| 4.5 | R1 | 4 | 13.72 | 12.95 | 11.61 | 9.91 | 11.06 | 11.61 |
| 4.5 | R1 | 5 | 10.47 | 11.23 | 9.81 | 11.94 | 10.19 | 10.47 |
| 4.5 | R2 | 3 | 12.02 | 12.77 | 10.49 | 11.29 | 9.07 | 11.29 |
| 4.5 | R2 | 4 | 13.05 | 12.47 | 10.63 | 11.68 | 11.41 | 11.68 |
| 4.5 | R2 | 5 | 13.26 | 11.02 | 11.92 | 10.68 | 9.28 | 11.02 |
| 4.5 | R3 | 3 | 13.19 | 11.66 | 11.48 | 13.10 | 12.51 | 12.51 |
| 4.5 | R3 | 4 | 13.37 | 11.28 | 10.98 | 12.87 | 10.63 | 11.28 |
| 4.5 | R3 | 5 | 13.54 | 11.25 | 10.59 | 13.23 | 11.55 | 11.55 |
| 4.0 | R0 | — | 12.74 | 8.17 | 9.82 | 11.29 | 8.11 | 9.82 |
| 4.0 | R1 | 3 | 13.23 | 11.65 | 11.33 | 13.00 | 9.68 | 11.65 |
| 4.0 | R1 | 4 | 9.35 | 10.29 | 10.43 | 9.75 | 8.37 | 9.75 |
| 4.0 | R1 | 5 | 11.11 | 8.05 | 9.30 | 8.77 | 7.51 | 8.77 |
| 4.0 | R2 | 3 | 8.16 | 8.36 | 9.19 | 8.71 | 6.53 | 8.36 |
| 4.0 | R2 | 4 | 11.57 | 8.49 | 12.52 | 8.09 | 9.61 | 9.61 |
| 4.0 | R2 | 5 | 7.92 | 9.13 | 10.65 | 10.40 | 7.49 | 9.13 |
| 4.0 | R3 | 3 | 10.08 | 8.60 | 8.18 | 10.73 | 7.25 | 8.60 |
| 4.0 | R3 | 4 | 8.77 | 9.09 | 11.07 | 10.99 | 8.03 | 9.09 |
| 4.0 | R3 | 5 | 10.37 | 9.37 | 10.96 | 10.97 | 7.44 | 10.37 |

R2 draw 3 failed the pre-test on the null and is kept in the medians, as preregistered.

**Primary outcome.** The median is over all of a rung's rides at that speed. The interval is the preregistered bootstrap (section 2.4) and is descriptive.

| Speed (m/s) | Rung | Rides | Median (s) | Range (s) | Minus R0 (s) | 95% interval (s) | Riders finishing, median | Generations to half of R0, median (range) |
|---|---|---|---|---|---|---|---|---|
| 4.5 | R0 | 5 | 12.45 | 11.38 to 12.91 | — | — | 52% | 8 (7 to 9) |
| 4.5 | R1 | 15 | 11.72 | 9.81 to 14.65 | −0.73 | −2.32 to +1.75 | 48% | 9 (6 to 14) |
| 4.5 | R2 | 15 | 11.41 | 9.07 to 13.26 | −1.04 | −2.11 to +0.26 | 44% | 8 (6 to 12) |
| 4.5 | R3 | 15 | 11.66 | 10.59 to 13.54 | −0.79 | −1.20 to +0.63 | 50% | 6 (6 to 11) |
| 4.0 | R0 | 5 | 9.82 | 8.11 to 12.74 | — | — | 25% | 8 (7 to 14) |
| 4.0 | R1 | 15 | 9.75 | 7.51 to 13.23 | −0.08 | −2.51 to +3.49 | 25% | 10 (7 to 18) |
| 4.0 | R2 | 15 | 8.71 | 6.53 to 12.52 | −1.12 | −4.58 to +1.50 | 13% | 9 (6 to 14) |
| 4.0 | R3 | 15 | 9.37 | 7.25 to 11.07 | −0.46 | −2.66 to +1.20 | 19% | 11 (5 to 19) |

- **Every R1 to R3 median is below R0's, but by little.** The losses are 6%, 8% and 6% at 4.5 m/s and 1%, 11% and 5% at 4.0 m/s, for R1, R2 and R3. All six intervals include zero, so these rides do not establish a loss on any rung. R2 at 4.5 m/s is the closest call: its upper limit moves between +0.03 and +0.26 s with the random stream of the bootstrap. They do not establish equality either: most intervals reach 2 s or more below R0.
- **R1 to R3 do not order by how much wiring they change.** R3 replaces about 60% of the connections, yet its medians are above those of R2, which keeps every connection.
- **Rewiring draws differ.** R1's draw medians at 4.5 m/s run from 10.47 s (draw 5) to 13.63 s (draw 3), and draw 3 is above R0's median.
- **Seeds matter more at 4.0 m/s.** R0's five seeds span 8.11 to 12.74 s there (SD 2.01 s), against 11.38 to 12.91 s at 4.5 m/s (SD 0.64 s).
- **Early single-seed results were misleading.** With seed 211 alone, 7 of 9 rewired draws rode above R0 at 4.5 m/s and 1 of 9 did at 4.0 m/s. Over all five seeds, neither pattern describes the medians.

**R3.5, R4 and R5.** Each has one ride with the primary readout, on the CPU, on draw 1 with CEM seed 211 at 4.5 m/s:

| Rung | Scale | Job | Riding time (s) | Finished |
|---|---|---|---|---|
| R3.5 | 0.47 | 38371 | 2.71 | 0% |
| R4 | 1.2 | 38372 | 2.96 | 0% |
| R5 | 2.0 | 38373 | 4.34 | 0% |

All three end below the 5.7 s hands-off floor. The preregistration allows CPU rides, provided they are reported as such.

### 3.4 Held-out replays

Each primary ride's final mean decoder is replayed with 48 riders for 15 s on the CPU: with unseen gust seeds 301 and 302, and at the training speed plus and minus 0.5 m/s. These replays are descriptive, and no prediction uses them. All 400 are done.

Each cell gives the median riding time over the rung's decoders, then the share of all riders that finish / leave the road / fall. Per-ride values are in Appendix A.

| Trained at (m/s) | Rung | Replays per condition | gust301 | gust302 | +0.5 m/s | −0.5 m/s |
|---|---|---|---|---|---|---|
| 4.5 | R0 | 5 | 14.06 (78 / 21 / 1%) | 14.19 (80 / 19 / 1%) | 13.10 (50 / 50 / 0%) | 7.84 (2 / 45 / 52%) |
| 4.5 | R1 | 15 | 14.52 (83 / 16 / 1%) | 14.56 (83 / 16 / 1%) | 12.52 (60 / 40 / 0%) | 7.66 (7 / 37 / 56%) |
| 4.5 | R2 | 15 | 13.64 (72 / 25 / 3%) | 13.74 (73 / 24 / 3%) | 12.77 (59 / 41 / 0%) | 8.55 (7 / 30 / 62%) |
| 4.5 | R3 | 15 | 13.87 (76 / 22 / 2%) | 14.07 (74 / 23 / 2%) | 12.35 (49 / 51 / 0%) | 7.93 (5 / 39 / 56%) |
| 4.0 | R0 | 5 | 12.90 (54 / 41 / 5%) | 12.54 (55 / 40 / 5%) | 11.27 (40 / 60 / 0%) | 7.33 (2 / 48 / 50%) |
| 4.0 | R1 | 15 | 12.74 (55 / 38 / 7%) | 12.85 (55 / 39 / 7%) | 10.46 (34 / 66 / 0%) | 6.80 (3 / 36 / 62%) |
| 4.0 | R2 | 15 | 11.04 (35 / 57 / 7%) | 10.60 (35 / 57 / 8%) | 9.19 (28 / 72 / 0%) | 7.47 (1 / 52 / 47%) |
| 4.0 | R3 | 15 | 10.99 (40 / 45 / 14%) | 11.67 (41 / 47 / 12%) | 10.19 (32 / 68 / 0%) | 6.65 (0 / 44 / 56%) |

- **Unseen gusts do not shorten the rides.** Riding times are at or above the last-generation values on every rung. The two are not directly comparable: the last generation averages 48 different candidate decoders, while a replay runs the single mean decoder on all 48 riders.
- **Slowing down costs the most on every rung.** At 0.5 m/s below the training speed, 0 to 7% of riders finish, and about half or more fall.
- **Speeding up costs lane keeping, not balance.** At 0.5 m/s above the training speed almost nobody falls, but 40 to 72% of riders leave the road. For decoders trained at 4.5 m/s, that test speed (5.0 m/s) is inside the self-stable range.
- **At 4.0 m/s, R2 and R3 decoders hold up less well than R0's under new gusts:** 35 to 41% of their riders finish, against 54 to 55% for R0 and 55% for R1.

Section 5 of the preregistration gives held-out tests to the primary rides only, so R3.5, R4 and R5 have none.

### 3.5 Outcomes of the predictions

Predictions are decided on the point medians, as preregistered. The intervals play no part.

| Prediction | Test | Result | Outcome |
|---|---|---|---|
| 1. R1 and R2 within one seed-SD of R0 at both speeds | R1, 4.5 m/s | 0.73 s apart, SD 0.64 s | fails |
| | R2, 4.5 m/s | 1.04 s apart, SD 0.64 s | fails |
| | R1, 4.0 m/s | 0.08 s apart, SD 2.01 s | holds |
| | R2, 4.0 m/s | 1.12 s apart, SD 2.01 s | holds |
| | **All four required** | | **fails** |
| 2. The break lies between R3 and R3.5 | R3 loses under 30%, 4.5 m/s | loses 6.3% | holds |
| | R3 loses under 30%, 4.0 m/s | loses 4.7% | holds |
| | R3.5 below 70% of R0, 4.5 m/s | 2.71 s, 22% of R0 (bound 8.72 s) | holds |
| | **All three required** | | **holds** |
| 3. R4 with its own top-32 readout rides no better than random-32 on R0 | replay, seed 201 | R4 8.51 s; random-32 4.39, 8.46 and 6.87 s, median 6.87 s | **fails** |
| 4. R5 fails the pre-test at every scale | pre-test, draw 1 (pilot) | passes at 2.0, weakly | **fails** |
| 5. If R4 rides as well as R0, riding is not a valid test | R4 at or above 11.81 s | 2.96 s | **condition not met** |

- **Prediction 1.** Realistic mapping errors cost slightly more than R0's seed-to-seed spread at 4.5 m/s. At 4.0 m/s the prediction holds mainly because R0's own spread is three times larger, so that half is a weak test. An SD from five seeds is itself imprecise.
- **Prediction 2.** This is the clearest result: with the fixed readout, keeping cell-type wiring keeps the behaviour, and keeping only each neuron's input statistics loses it. The R3.5 clause rests on one ride of one draw that the pilots had used.
- **Prediction 3.** R4's degree-preserving wiring carries enough signal to ride longer than a typical random readout of the real brain. The margin over the best random draw is only 0.04 s, and R4 has one ride and one draw, so this is weak evidence.
- **Prediction 5.** Because the condition is not met, Track B does not become the headline result. As preregistered, this does not show that riding is a valid acceptance test, because the readout was chosen on R0. R4's top-32 ride bears on that question: 7.12 s in the last generation, against 2.96 s with the primary readout and a 9.21 s median for R0's own top-32 rides. A readout screened on R4 recovers much of the gap.

### 3.6 Secondary design

These 38 rides are secondary, and only prediction 3 uses any of them. All ran at 4.5 m/s unless stated, 60 generations, on the GPU. Values are last-generation means, so prediction 3's replayed values above differ from them.

| Ride | Seed | Job | Riding time (s) | Riders finishing |
|---|---|---|---|---|
| R0 top-32 | 211 | 39545 | 8.81 | 8% |
| R0 top-32 | 212 | 39564 | 7.61 | 2% |
| R0 top-32 | 213 | 39578 | 9.50 | 25% |
| R0 top-32 | 214 | 39588 | 9.22 | 6% |
| R0 top-32 | 215 | 39595 | 9.21 | 13% |
| R1 draw 3 top-32 | 211 | 39633 | 11.06 | 40% |
| R1 draw 4 top-32 | 211 | 39637 | 10.98 | 25% |
| R1 draw 5 top-32 | 211 | 39647 | 7.52 | 2% |
| R2 draw 3 top-32 | 211 | 39652 | 8.02 | 6% |
| R2 draw 4 top-32 | 211 | 39674 | 11.02 | 38% |
| R2 draw 5 top-32 | 211 | 39688 | 10.10 | 17% |
| R3 draw 3 top-32 | 211 | 39697 | 11.74 | 38% |
| R3 draw 4 top-32 | 211 | 39704 | 10.92 | 31% |
| R3 draw 5 top-32 | 211 | 39710 | 10.53 | 27% |
| R4 at 1.2 top-32 | 211 | 39602 | 7.12 | 6% |
| R0 random-32, `READOUT_SEED` 0 | 211 | 39604 | 3.28 | 0% |
| R0 random-32, `READOUT_SEED` 1 | 211 | 39606 | 6.04 | 0% |
| R0 random-32, `READOUT_SEED` 2 | 211 | 39619 | 5.25 | 0% |
| R0 bypass, 4.5 m/s | 211 | 39716 | 14.17 | 83% |
| R0 bypass, 4.0 m/s | 211 | 39723 | 12.64 | 69% |
| R0 model-side w0.9 | 211 | 39726 | 13.99 | 77% |
| R0 model-side w0.9 | 212 | 39732 | 11.96 | 58% |
| R0 model-side w0.9 | 213 | 39735 | 12.01 | 56% |
| R0 model-side w1.1 | 211 | 39740 | 11.88 | 50% |
| R0 model-side w1.1 | 212 | 39743 | 10.47 | 27% |
| R0 model-side w1.1 | 213 | 39748 | 9.19 | 19% |
| R0 model-side tmbr18 | 211 | 39815 | 12.16 | 58% |
| R0 model-side tmbr18 | 212 | 39818 | 9.77 | 29% |
| R0 model-side tmbr18 | 213 | 39822 | 11.30 | 48% |
| R0 model-side tmbr22 | 211 | 39824 | 13.15 | 60% |
| R0 model-side tmbr22 | 212 | 39826 | 10.97 | 31% |
| R0 model-side tmbr22 | 213 | 40016 | 11.43 | 42% |
| R0 model-side tau4.5 | 211 | 40034 | 13.28 | 69% |
| R0 model-side tau4.5 | 212 | 40218 | 12.52 | 60% |
| R0 model-side tau4.5 | 213 | 40268 | 11.95 | 44% |
| R0 model-side tau5.5 | 211 | 40546 | 12.30 | 58% |
| R0 model-side tau5.5 | 212 | 40738 | 11.77 | 48% |
| R0 model-side tau5.5 | 213 | 40859 | 10.87 | 38% |

- **Screened readout (top-32 plus lane).** R0's median is 9.21 s, about 3 s below its hand-picked readout. As the preregistration expected, it is a floor on what a screened readout carries. With one seed each, the medians over three draws are R1 10.98 s, R2 10.10 s and R3 10.92 s, all above R0's. With this readout, too, R1 to R3 show no loss.
- **Random readout.** Three random sets of 32 descending neurons on R0 ride 3.28 to 6.04 s in the last generation, around the 5.7 s hands-off floor.
- **Sensory bypass.** Reading the sense populations directly rides 14.17 s at 4.5 m/s and 12.64 s at 4.0 m/s. This is the ceiling: the sense signals alone are enough to ride, so riding measures whether the wiring passes them through to the readout.
- **Neuron-model error.** Changing one model parameter of R0 by 10% gives these medians over seeds 211 to 213, against R0's 12.45 s: synaptic scale ×0.9 12.01 s and ×1.1 10.47 s; membrane time constant 18 ms 11.30 s and 22 ms 11.43 s; synaptic time constant 4.5 ms 12.52 s and 5.5 ms 11.77 s. These shifts (+0.07 to −1.98 s) are of the same size as those of R1 to R3 (−0.73 to −1.04 s). A 10% error in the neuron model can therefore matter as much as the wiring errors tested here.

## 4. Results: Tracks B and C

This section reports the decoder-free predictions (Track B) and decodability (Track C). Track B has a confirmatory run, done after the `prereg-v1` tag of 9 November. Track C has a pilot, run on 8 November before the tag, and a confirmatory run on 15 and 16 November. Neither track carries a numbered prediction in preregistration section 8. Section 4.4 sets out which predictions these results touch.

### 4.1 Track B: confirmatory scores

**Design.** The scored items are the six scored rows of `docs/track_b_predictions.csv`: sugar to MN9, bitter suppression, Ir94e suppression, dose response, loom to the giant fiber, and loom to DNp02/DNp11. Two further rows are controls and are reported only. Taste groups are driven on both sides.

A row passes on a brain if two things hold:
- its difference has the expected sign;
- the difference is at least half as large as on the real wiring at scale 0.47.

A rung's score is the fraction of scored rows passed, averaged over its draws (preregistration section 6). The preregistration fixes the number of draws but not which ones. They were picked before any run, so that no Track B pilot had used them:
- R1 and R2: draws 101 to 200.
- R3, R3.5, R4 and R5: draws 3 to 5.

Every rung was scored at 0.47. R4 and R5 were also scored at their closed-loop scales of 1.2 and 2.0. R3.5's closed-loop scale is 0.47, so it has one score.

**Runs.**
- R0 reference: job 38414. It came out identical to the pilot's `final/r0.json`.
- Test run on draw 101 of R1 and of R2: job 38415.
- Remaining runs: jobs 38416 to 38429, from 2026-11-10 01:33 to 13:52. All completed, covering 218 brains with no failed draw.
- Sources: `results/track_b/confirmatory/scores.json`, scored with `tools/track_b_score.py --by-rung`.

| Rung | Scale | Draws | Mean score | Draws by score |
|---|---|---|---|---|
| R0 | 0.47 | 1 | 1.000 | |
| R1 | 0.47 | 100 | 0.682 | 31 at 1.0, 27 at 0.83, 2 at 0.67, 40 at 0.33 |
| R2 | 0.47 | 100 | 0.993 | 96 at 1.0, 4 at 0.83 |
| R3 | 0.47 | 3 | 1.000 | |
| R3.5 | 0.47 | 3 | 0.000 | |
| R4 | 0.47 / 1.2 | 3 / 3 | 0.000 / 0.000 | |
| R5 | 0.47 / 2.0 | 3 / 3 | 0.000 / 0.056 | one draw at 2.0 (draw 4, 0.17) passes loom to DNp02/DNp11 |

The ladder therefore has three tiers:
- R0, R2 and R3 score at or near full.
- R1 is in between.
- Every rung from R3.5 up scores at or near zero.

**The R1 split.** R1's scores are bimodal, and the mean of 0.682 sits between the two modes:
- 58 of 100 draws score 0.83 or 1.0.
- 40 draws score 0.33, which means they pass the two loom rows only.
- 2 draws score 0.67.

R1 loses only taste rows. Both loom rows pass on all 100 draws, with medians of 255 and 174 Hz against R0's 264 and 183 Hz.

The four taste rows mostly keep their sign but fall below half of R0. The R1 medians are 18, -17, -16 and 2.4 Hz, against R0's 30, -30, -30 and 7.4 Hz.

Of the 191 failed R1 rows, 13 are sign flips; the rest keep their sign but fall short of half of R0. When one taste row fails, the others usually fail with it.

The 191 failed rows by row (`scores.json`):

| Row | Failed draws |
|---|---|
| Dose response | 63 |
| Ir94e suppression | 45 |
| Bitter suppression | 43 |
| Sugar to MN9 | 40 |

**R2.** R2 loses only the dose-response row. It fails on 4 draws, by size, not by sign.

**R3.5, R4 and R5.** The taste rows give exactly 0 Hz difference: no response reaches MN9 or the suppression readouts. They therefore fail by sign. The loom rows keep at most a fraction of R0's difference.

The closed-loop scales (R4 at 1.2, R5 at 2.0) do not bring the rows back. The single nonzero entry is R5 draw 4 at 2.0, which passes loom to DNp02/DNp11 and scores 0.17.

**Caveats.** Several choices were made after the Track B pilot had been seen (preregistration sections 6 and 9a, point 10), so this part of Track B is not blind:
- the half-of-R0 criterion;
- the choice of rows;
- the two-sided taste drive;
- dropping the two rows that failed on the real wiring (water to MN9, JO-F to MDN).

**Pilots before the tag, for context only.** The first Track B pilot (jobs 38186 and 38187) used five signed rows of the draft CSV and right-side taste drive only. On it, R0 and every R1 to R3 draw scored 0.6, and R3.5, R4 and R5 scored 0. Driving the left side instead (job 38189), sugar drove MN9 at 0.13 Hz on R0, against 22.48 Hz from the right.

### 4.2 Track C: pilot decodability (R0 to R3 only)

**Status.** Everything in this subsection is a pilot from before the tag. The confirmatory run is in section 4.3.

**Data.**
- One replay per brain of a final CEM mean decoder: hand-picked readout, draw 1, 48 riders × 15 s, seed 201, no off-road rule.
- Jobs 38178 to 38181. R1 uses the seed-202 decoder, because the seed-201 search stalled.
- Spike counts of all 1,314 descending neurons and 67 wing motor neurons, in 100 ms bins.

**Analysis.**
- Ridge regression to roll rate (job 38185, `tools/track_c.py`, `results/track_c/<rung>.json`).
- 7,200 samples per brain, five folds over riders. R² is pooled out of fold.
- N90 is the number of neurons needed to reach 90% of a reference R². Neurons are added either in the brain's own screen order or in 20 random orders.
- Random orders are drawn over all of a site's neurons, silent ones included.

**Descending site.**

| Brain | Active neurons | R² of the site | Target R² | N90, screen order | N90, random: median (25–75%) | Random, active only: median |
|---|---|---|---|---|---|---|
| R0 | 393 of 1,314 | 0.962 | 0.866 | 3 | 277 (188–355) | 73 |
| R1 | 350 | 0.927 | 0.834 | 3 | 454 (345–574) | 100.5 |
| R2 | 408 | 0.964 | 0.867 | 3 | 249.5 (144–345) | 57.5 |
| R3 | 371 | 0.958 | 0.863 | 3 | 297 (188–385) | 80 |

**Wing-motor site, against its own R².** This is the reference chosen on 2026-11-09 (preregistration 9a, point 9).

| Brain | Active neurons | R² of the site | Target R² | N90, screen order | N90, random: median (25–75%) | Random, active only: median |
|---|---|---|---|---|---|---|
| R0 | 33 of 67 | 0.909 | 0.818 | 4 | 29.5 (24–34) | 14 |
| R1 | 31 | 0.903 | 0.812 | 4 | 37 (25–43) | 14 |
| R2 | 35 | 0.905 | 0.814 | 3 | 31 (24–35) | 13.5 |
| R3 | 40 | 0.867 | 0.780 | 6 | 35.5 (30–42) | 17.5 |

**Wing-motor site, against the descending R².** This reference is shown for comparison only. Screened N90 is 7, 4, 7 and 29 on R0 to R3. R3's wing-motor site reaches 0.867 against a target of 0.863, so its 29 sits at the edge of what that site can reach.

**What the pilot shows.**
- Screened neurons are far cheaper than random ones at the descending site. N90 is 3 in screen order on all four brains, against random-order medians of 249.5 to 454.
- With these data, N90 does not separate R0 to R3.
- The roll-rate SD differs between the replays: 0.42, 0.27, 0.43 and 0.40 on R0 to R3. Each brain rides under its own decoder.

**Limits.**
- One replay seed and one rewiring draw per brain.
- Closed loop: a neuron can predict roll rate because it follows the haltere input, or because the decoder reads it and steers.
- The ridge penalty is chosen once per site.
- One replay per brain cannot say whether R3's difference at the wing-motor site is real.

**Not yet measured on R3.5 to R5.** The pilot needs a decoder to replay. When it ran, no rung past R3 had one: R3.5 and R5 had not been ridden, and the R4 pilot did not learn.

Each of these rungs now has one confirmatory ride. None finishes a rider in its last generation.

| Rung | Job | Scale | Riding time (s) |
|---|---|---|---|
| R3.5 | 38371 | 0.47 | 2.71 |
| R4 | 38372 | 1.2 | 2.96 |
| R5 | 38373 | 2.0 | 4.34 |

Section 4.3 has Track C on these rides.

### 4.3 Track C: confirmatory decodability (15 and 16 November)

**Status.** Confirmatory, run after the tag to the specification fixed in preregistration section 10, entry 1, before any confirmatory Track C data existed. Section 8 has no Track C prediction, so nothing here tests one. Every number is from `fly-brain docs/CURRENT_NUMBERS.md` ("Confirmatory Track C at the front of the queue") and `fly_brain/results/track_c/confirmatory/`.

**Data.**
- One replay per brain of the final CEM mean decoder of seed 211 at 4.5 m/s: R0; R1, R2 and R3 draws 3 to 5; R3.5, R4 and R5 draw 1 at 0.47, 1.2 and 2.0 (jobs 38860 to 38885, CPU, 8 to 15 min each, all on the first try).
- 48 riders, 15 s, replay seed 201, off-road rule off, so riders who leave the road keep riding. These finish fractions (96 to 100% on R0 to R3, 65% on R4, 2% on R5, 0% on R3.5) are recordings, not riding results.
- A new recorder writes 10 ms counts; summed to 100 ms they reproduce the pilot's R0 counts exactly (job 38854, 1,984,385 spikes).
- R3.5's riders had all fallen by 12 s, so its counts cover 12 s. On R5, 22 of 48 riders bailed out through the giant-fibre escape.
- Analyses: N90 (job 38887), simulated jGCaMP8 (job 38889) and probe distance (job 38893).

**N90 with spike counts, descending site (1,314 neurons), each site's own R² as the reference.** Samples are rider-bins of 100 ms with the rider up for the whole bin.

| Brain | Samples | R² of the site | N90, screen order | N90, random: median (25–75%) | Random, active only: median |
|---|---|---|---|---|---|
| R0 | 7,123 | 0.97 | 3 | 171 (139–324) | 52 |
| R1 draws 3 / 4 / 5 | 7,195–7,200 | 0.94 / 0.92 / 0.95 | 3 / 2 / 2 | 385 / 382 / 336 | 77 / 110 / 67 |
| R2 draws 3 / 4 / 5 | 7,146–7,157 | 0.96 / 0.93 / 0.96 | 2 / 3 / 2 | 259 / 391 / 315 | 78 / 115 / 81 |
| R3 draws 3 / 4 / 5 | 7,200 | 0.95 / 0.97 / 0.94 | 3 / 3 / 3 | 315 / 198 / 315 | 78 / 55 / 82 |
| R3.5 at 0.47 | 2,190 | 0.87 | 14 | 585 (515–688) | 86 |
| R4 at 1.2 | 5,890 | 0.89 | 14 | 567 (452–692) | 180 |
| R5 at 2.0 | 3,960 | 0.92 | 19 | 361 (293–425) | 308 |

At the wing-motor site (67 neurons), N90 in screen order is 2 to 5 on R0 to R3 against random medians of 29 to 39, and 7, 7 and 15 on R3.5, R4 and R5, where the site's R² falls to 0.45, 0.61 and 0.53. The secondary reference (the wing-motor site against 90% of the descending R²) is reached on 8 of 13 brains, at 5 to 9 neurons in screen order; not on R0, R3 draw 5, R3.5, R4 or R5.

**Simulated jGCaMP8.** The primary rows are jGCaMP8m with saturation and 100 photons per neuron per 33.3 ms frame, at 30 Hz and at 10 Hz (own acquisition); spikes on the same frames are the baseline.
- On R0 to R3, 8m at 30 Hz keeps 35 to 60% of the spike R² at the descending site (0.29 to 0.55 against 0.82 to 0.91) and 20 to 40% at the wing-motor site; at 10 Hz, 27 to 52% and 17 to 35%. N90 in screen order rises to 73 to 204 descending neurons at 30 Hz (53 to 257 at 10 Hz), against 2 to 6 with spikes, and screen order still beats random order (medians 699 to 876).
- On R3.5, R4 and R5 the loss is smaller. At 30 Hz their 8m R² is 0.87 to 1.07 times the spike R² at the descending site and 1.20 to 1.83 times at the wing-motor site; at 10 Hz it is 0.68 to 0.94 and 0.70 to 1.12 times. Calcium beats spikes only against the noisy 33 ms spike baseline, and clearly only on R5. These brains' spike readout already needs 14 to 41 neurons. Why the indicator reads them comparatively well has not been looked into.
- jGCaMP8f gives a higher R² than 8m at the descending site on every brain, and 8s a much lower one (its rows are the least reliable: about 29% of the start-up transient remains after the 1 s burn-in). The linear row differs from 8m in kinetics as well as saturation, so it only bounds what saturation costs. The photon budget (30 to 300) moves R² by at most 0.09.
- N90 under calcium is fragile: screen-order curves have plateaus just under the target, and N90 for the same brain differs by a factor of up to about 3.5 between 10 Hz own acquisition and the averaged 30 Hz movie.
- Culture kinetics at room temperature stand in for fly neurons in vivo.

**Probe distance.** A ball of radius 10, 25 or 50 µm records every neuron whose soma lies inside it, site neuron or not; its centre misses a named target by 0 to 50 µm along 20 directions. Medians over directions:

| Brains | DNp20_R, r 10: d 0 / 10 / 25 | r 25: d 0 / 25 / 50 | r 50: d 0 / 50 | hg4 MN_L, r 10: d 0 | r 25: d 0 | r 50: d 0 |
|---|---|---|---|---|---|---|
| R0 to R3 (range over 10 brains) | 0.63–0.78 / 0.42–0.54 / 0.00–0.01 | 0.71–0.86 / 0.62–0.77 / 0.05–0.17 | 0.81–0.89 / 0.75–0.86 | 0.06–0.44 | 0.18–0.54 | 0.25–0.65 |
| R3.5 / R4 / R5 | 0.06 / 0.01 / 0.14 on target | 0.50 / 0.68 / 0.85 on target | 0.73 / 0.82 / 0.95 on target | 0.00 / 0.02 / 0.06 | 0.10 / 0.33 / 0.47 | 0.18 / 0.34 / 0.65 |

- On R0 to R3, the 10 µm ball on DNp20_R gives 68 to 81% of the site's R². Off target the result depends strongly on the direction of the miss: at d = 10 the 25 to 75% range runs from 0.03–0.12 at its low end to 0.62–0.78 at its high end, and some of the zeros at larger d are balls that hold no neuron (for example 5 of 20 directions at d = 25 for the 10 µm ball on DNp20_R).
- On R3.5, R4 and R5 the 10 µm balls on the primary targets carry almost nothing; the replicate DNp20_L keeps 0.17 on R4 and 0.46 on R5. Larger balls, which hold 301 to 1,784 neurons around DNp20_R, recover much of the site's R², and on R5 can exceed it, because a ball is not limited to the site.
- The wing-motor target hg4 MN_L is weaker and varies more between brains; its replicate hg4 MN_R is weaker still at small radii on most brains.

**What the confirmatory run shows.**
- With spikes, screened neurons are far cheaper than random ones at the descending site on every brain. N90 at the descending site is 2 or 3 on R0 to R3 and 14 to 19 on R3.5 to R5, so it separates R0 to R3 from R3.5, R4 and R5 but not R0 to R3 from each other. The two groups also differ in decoder, riding and sample count, so this is not a clean measure of wiring alone.
- The random-order contrast is partly a silent-neuron effect: 69 to 77% of the descending site is silent on R0 to R3, and random orders drawn only from active neurons need 52 to 115.
- The simulated indicator (kinetics, saturation and photon noise together) costs R0 to R3 40 to 65% of the descending-site signal and most of the wing-motor signal, and makes N90 large and unstable.
- On R0 to R3 a 10 µm probe on DNp20_R keeps about two thirds of its on-target median R² (about half the site's R²) at a 10 µm miss and close to none at 25 µm; the wing-motor target hg4 MN_L is weaker throughout. On R3.5 to R5 the 10 µm balls on the primary named somata carry almost nothing, and only larger balls find the signal.

**Limits.**
- One replay per brain, one CEM seed, riders kept on after leaving the road, so the states differ from training.
- Closed loop: a neuron can predict roll rate because it follows the haltere input, or because the decoder reads it and steers.
- R3.5, R4 and R5 have fewer samples (2,190 to 5,890 against about 7,200), because their riders fall or bail early.
- Screen order comes from each brain's own passenger screen, made on the GPU for R1 to R3 draws 3 to 5 and on the CPU for the others.


### 4.4 Which predictions these results bear on

**No prediction is tested by Track B or Track C.** The preregistration states no numerical Track B prediction. Section 4.1 is reported as the decoder-free result of section 6. Track C likewise has no numbered prediction; its confirmatory run (section 4.3) is descriptive.

**Prediction 2 (transition between R3 and R3.5).** Prediction 2 is stated on riding time, and it holds (section 3.5). Track B falls at the same place: R3 scores 1.000 and R3.5 scores 0.000.

**Prediction 5 (Track B as headline).** This prediction makes Track B the headline result only if R4's single ride rides as well as R0, meaning at or above R0's primary outcome minus one seed-SD. R4 rode 2.96 s against a threshold of 11.81 s (12.45 − 0.64 s), so the condition is not met.

**Prediction 4 (R5 fails the pre-test at every scale).** This prediction concerns the transmission pre-test, not Track B. R5's Track B score at its closed-loop scale (0.056) is reported next to it and does not decide it.

**Predictions 1 and 3.** Neither uses Track B or Track C.

## 5. Status, deviations and limitations

### 5.1 Milestones

| Milestone | Date | Status on 2026-12-25 |
|---|---|---|
| M2: interim three-row figure (riding, decoder-free predictions, decodability; R0 to R5 on a shared axis) | 13 Nov 2026 | Done. First version 2026-11-11, after three independent reviews. It is built by `tools/interim_figure.py` and written to `site/figures/interim.{svg,png,json}`, with data up to 2026-11-11. |
| All runs done (semester plan) | 20 Nov 2026 | Missed. The last primary ride finished on 2026-12-03 and the last secondary ride on 2026-12-11. |
| M3: semester report (figure, methods, a ledger of every job, all code and decoders released) | 4 Dec 2026 | Not finished by that date. This draft now has every preregistered result; the figure and the archived release are still to do. |
| Confirmatory and secondary rides | Jun 2027 | Done on 2026-12-11. |

The interim figure has not been redrawn since seed 212 at 4.5 m/s, so its row A shows only part of the primary rides. It has three rows:

- **Row A:** the last-generation riding time of every finished hand-picked-readout search at 4.5 m/s. These are the 60-generation searches, plus R0's three gate pilots, which stopped at 58, 57 and 60 generations. Confirmatory rides are shown filled and pilots open.
- **Row B:** the Track B confirmatory score for each draw.
- **Row C:** the confirmatory Track C N90 at the descending site on all 13 confirmatory brains: 2 or 3 in screen order on R0 to R3, 14 to 19 on R3.5, R4 and R5.

### 5.2 What is done

**Track A, primary design.** All 100 rides (`results/rungs/conf_*/v*_s21*/cem.json`) and their 400 held-out replays.

The 9 confirmatory draws took the 30-brain pre-test at scale 0.47 (job 38261). R2 draw 3 fails it, on the null only. As section 5 of the preregistration requires, it was ridden anyway, it is reported, and it enters the medians.

**Track A, single rides at each rung's closed-loop scale.** All three are done, on the CPU, on draw 1 with CEM seed 211 at 4.5 m/s:

| Rung | Job | Riding time (s) | Finished |
|---|---|---|---|
| R3.5 at scale 0.47 | 38371 | 2.71 | 0% |
| R4 at scale 1.2 | 38372 | 2.96 | 0% |
| R5 at scale 2.0 | 38373 | 4.34 | 0% |

**Track A, secondary design.** All 38 rides and prediction 3's four replays (section 3.6).

**Track B.** Done: R0's reference (job 38414), a one-draw test (job 38415) and the remaining runs, jobs 38416 to 38429 (218 brains, no failed draw). `results/track_b/confirmatory/scores.json` holds 219 brains: R0's reference and 218 rewired brains. The preregistration gives no numerical Track B prediction, so this result does not test anything.

**Track C.** Done: the pilot on R0 to R3 (`results/track_c/r0..r3.json`) and the confirmatory run on all 13 brains (`results/track_c/confirmatory/`).

**Predictions.** All five have an outcome: prediction 2 holds, predictions 1, 3 and 4 fail, and prediction 5's condition is not met (section 3.5).

**Still to do for the final report.** Redraw the figure with all rides, bring fly-brain's ledger up to date, and make the archived release (section 6).

### 5.3 Queue

From 2026-11-11 all remaining work ran as one relay (`tools/submit_serial.py --next`), one job at a time: the primary rides, each followed by its held-out replays, then the secondary rides, then prediction 3's four replays. The confirmatory Track C links went to the front on 2026-11-15. That list was finished on 2026-12-11.

**Exploratory follow-up.** On 2026-12-13 a further set of runs, E1, was queued (fly-brain `tools/explore_e1.py`, commit 2cb931c). It adds 19 rides with screened readouts on R3.5, R4 and R5 and more random-32 draws on R0, and it replays every screened and random decoder. It asks whether the collapse past R3 remains when each brain gets its own readout. E1 was planned after the primary results existed and is not part of the preregistered test. One of its 19 rides was done on 2026-12-25. Its results are not reported here, because its script allows a final reading only once every group is complete.

### 5.4 Deviations from the preregistration

Section 10 of the preregistration, as published in this repository, has one entry. fly-brain's `tools/explore_e1.py` cites an entry 2 (2026-12-13) for the exploratory follow-up; that entry has not been published here yet. Entry 1 (2026-11-15, before any confirmatory Track C data was recorded) fixes the Track C points section 7 left open: which decoders are replayed, the ride conditions (off-road rule off), 10 ms bins summed to 100 ms with an exact check against the pilot, screens, the N90 reference, the jGCaMP8 model and the probe geometry. Points (b), (c) and (e) depart from the pilot procedure; none changes a prediction.

The move to one job at a time on 2026-11-11 is not a deviation. The cluster QoS sets one running job per user (`MaxJobsPU=1`). Slurm does not enforce that limit, but the queue had been holding 2 of the node's 3 GPUs while another user waited. The rides and their order did not change. The only effect is that the time left roughly doubled.

The preregistration left three details open. They were filled in as follows:

- **Track B draws.** The preregistration gives the number of draws but not which ones. They were picked before any run so that no Track B pilot had used them: R1 and R2 use draws 101 to 200; R3, R3.5, R4 and R5 use draws 3 to 5.
- **Held-out speed conditions.** Section 5 gives gust seeds only for the gust test. The speed conditions reuse replay seed 301.
- **Single rides on the CPU.** The three single rides ran on the CPU because the GPUs were taken. Section 5 allows this, and they are reported as CPU runs.

### 5.5 Limitations

- **Few seeds and draws.** R0 has five rides per speed, and each of R1 to R3 has three draws of five seeds. The intervals are wide: at 4.0 m/s they span 3.9 to 6.1 s. Differences of 1 s or less between rungs are not resolved.
- **One ride past R3.** R3.5, R4 and R5 each have one draw, one CEM seed and one CPU ride with the primary readout. The size of the drop is far outside the spread seen on R0 to R3, but its variation between draws is unknown.
- **GPU nondeterminism.** The engine adds synaptic input with `index_add_` (`brain/engine.py:134`). On a GPU these additions happen in no fixed order, so two runs with the same seed drift apart. Jobs 36543 and 36555 ran the same search with the same seed. Both ended with 35 of 48 riders finishing, but with 885 and 836 finished attempts overall. A CPU run does not reproduce a GPU run either, because the random streams differ by device. The R3.5, R4 and R5 single rides ran on the CPU, the primary rides on the GPU. Each run is one sample and is quoted with its job id.
- **Pilot and confirmatory.** Runs before the `prereg-v1` tag (2026-11-09) are pilots. They used rewiring draws 1 and 2 and CEM seeds 201 to 203 (203 on R0 only), mostly on the CPU. Confirmatory rides use draws 3 to 5 and seeds 211 to 215.
  - The riding predictions were informed by the pilots, so they are not blind.
  - R3.5, R4 and R5 ride draw 1, which the pilots used. For R4 this includes a pilot ride with the primary readout. Predictions 3 and 5, and the R3.5 clause of prediction 2, are therefore not tested on a new draw.
  - In Track B, the half-of-R0 criterion, the choice of rows and the bilateral drive were set after the pilot.
- **Readout chosen on R0.** The primary readout (42 cell types, 112 neurons on R0, plus the lane channel) was chosen on the real wiring, after the pilots, so it favours R0. A rung that loses riding time is not, by itself, evidence that the rung carries no usable signal.
- **Top-32 readout is a floor.** On R0, the secondary top-32 readout with the lane channel did not hold the lane in the pilot, and its five confirmatory searches ride about 3 s shorter than the primary readout's. Its results are read only as a floor on what a screened readout carries.

## 6. Data and code availability

| Item | Location |
|---|---|
| Project repository (preregistration, Track B prediction table, figure scripts, site) | github.com/victory-c/scrambled-brains |
| Simulator, rung generators, ride and replay pipeline, results and ledger (`docs/CURRENT_NUMBERS.md`, `JOBS.md`) | github.com/victory-c/fly-brain |
| Project site and interim figure | victory-c.github.io/scrambled-brains |
| Track A statistics (medians, intervals, predictions, Appendix A) | `tools/track_a_stats.py` in victory-c/scrambled-brains |
| Preregistration | `docs/PREREGISTRATION.md` in victory-c/scrambled-brains, fixed by git tag `prereg-v1` (2026-11-09) |
| Track B predictions | `docs/track_b_predictions.csv` in victory-c/scrambled-brains |
| Interim figure values with source files | `site/figures/interim.json` in victory-c/scrambled-brains |
| Archived release (code, decoders, traces, job ledger) | Zenodo [pending: release with the semester report] |

The simulator implements the Shiu et al. 2024 leaky integrate-and-fire model and matches Brian2 spike for spike (`tests/test_brian2.py`). It runs on the male CNS v1.0 connectome (Janelia FlyEM, Cambridge, Google; CC BY 4.0).

Each Track A search writes its results to `results/rungs/<tag>/v<speed>_s<seed>/cem.json`, and its held-out replays go under `heldout/`. Track B results are in `results/track_b/confirmatory/`, the Track C pilot in `results/track_c/`, and the confirmatory Track C in `results/track_c/confirmatory/`.

## Appendix A. Every primary ride

Riding time, finish fraction and the mean over the last five generations come from the search. The lane-filter gain is that of the final mean decoder. The last four columns are its held-out replays: riding time in seconds, with riders finished out of 48 in brackets. All rides ran on the GPU for 60 generations, and all replays on the CPU. The table is printed by `tools/track_a_stats.py`.

| Speed (m/s) | Seed | Rung | Draw | Job | Riding time (s) | Finished | Last five gen. (s) | Lane-filter gain | gust301 | gust302 | +0.5 m/s | −0.5 m/s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4.5 | 211 | R0 | — | 38263 | 12.79 | 63% | 12.43 | +0.02 | 14.05 (38) | 14.80 (46) | 13.10 (28) | 7.77 (0) |
| 4.5 | 211 | R1 | 3 | 38264 | 14.65 | 85% | 14.32 | −0.11 | 14.75 (44) | 15.00 (48) | 14.61 (42) | 12.71 (24) |
| 4.5 | 211 | R1 | 4 | 38265 | 13.72 | 71% | 13.02 | −0.09 | 14.89 (46) | 14.84 (47) | 14.45 (42) | 11.43 (10) |
| 4.5 | 211 | R1 | 5 | 38266 | 10.47 | 42% | 10.15 | −0.02 | 13.56 (36) | 13.87 (41) | 10.10 (17) | 7.85 (0) |
| 4.5 | 211 | R2 | 3 | 38267 | 12.02 | 44% | 11.53 | −0.05 | 11.92 (26) | 11.99 (24) | 12.13 (27) | 8.89 (4) |
| 4.5 | 211 | R2 | 4 | 38268 | 13.05 | 71% | 13.35 | −0.16 | 15.00 (48) | 14.63 (44) | 14.32 (42) | 12.31 (18) |
| 4.5 | 211 | R2 | 5 | 38269 | 13.26 | 71% | 13.05 | −0.07 | 14.21 (41) | 14.46 (42) | 11.08 (19) | 8.76 (4) |
| 4.5 | 211 | R3 | 3 | 38270 | 13.19 | 60% | 13.10 | −0.18 | 14.07 (33) | 14.15 (34) | 10.99 (15) | 10.50 (9) |
| 4.5 | 211 | R3 | 4 | 38271 | 13.37 | 69% | 11.83 | −0.13 | 13.87 (34) | 13.05 (30) | 11.42 (17) | 7.19 (0) |
| 4.5 | 211 | R3 | 5 | 38272 | 13.54 | 75% | 13.25 | −0.13 | 14.54 (43) | 14.40 (39) | 9.35 (14) | 11.52 (10) |
| 4.5 | 212 | R0 | — | 38798 | 12.45 | 52% | 11.36 | −0.10 | 13.77 (33) | 13.02 (30) | 11.56 (13) | 7.84 (0) |
| 4.5 | 212 | R1 | 3 | 38802 | 12.38 | 73% | 13.62 | −0.18 | 14.90 (47) | 15.00 (48) | 14.66 (42) | 5.17 (1) |
| 4.5 | 212 | R1 | 4 | 38806 | 12.95 | 60% | 12.46 | −0.12 | 14.94 (47) | 14.88 (46) | 14.54 (42) | 8.91 (1) |
| 4.5 | 212 | R1 | 5 | 38815 | 11.23 | 38% | 11.26 | −0.15 | 13.66 (36) | 12.66 (31) | 11.12 (25) | 7.57 (1) |
| 4.5 | 212 | R2 | 3 | 38824 | 12.77 | 60% | 12.00 | −0.08 | 13.64 (35) | 13.57 (39) | 10.60 (21) | 8.56 (2) |
| 4.5 | 212 | R2 | 4 | 38831 | 12.47 | 58% | 12.96 | −0.18 | 14.92 (47) | 14.34 (43) | 14.91 (46) | 7.01 (1) |
| 4.5 | 212 | R2 | 5 | 38835 | 11.02 | 48% | 11.28 | −0.06 | 14.50 (44) | 14.41 (41) | 12.77 (30) | 5.40 (0) |
| 4.5 | 212 | R3 | 3 | 38847 | 11.66 | 40% | 12.36 | −0.16 | 13.58 (31) | 13.26 (34) | 12.35 (21) | 8.44 (2) |
| 4.5 | 212 | R3 | 4 | 38897 | 11.28 | 35% | 10.50 | −0.11 | 13.77 (36) | 13.48 (36) | 12.71 (26) | 5.20 (0) |
| 4.5 | 212 | R3 | 5 | 38902 | 11.25 | 38% | 11.63 | −0.15 | 14.64 (44) | 14.35 (38) | 14.17 (39) | 7.44 (0) |
| 4.5 | 213 | R0 | — | 39010 | 11.88 | 48% | 12.07 | −0.23 | 14.29 (41) | 12.89 (34) | 13.29 (28) | 8.64 (2) |
| 4.5 | 213 | R1 | 3 | 39017 | 14.12 | 81% | 14.42 | −0.27 | 15.00 (48) | 14.92 (47) | 14.65 (43) | 7.66 (1) |
| 4.5 | 213 | R1 | 4 | 39029 | 11.61 | 48% | 12.53 | −0.17 | 13.57 (37) | 14.70 (43) | 10.71 (13) | 10.92 (8) |
| 4.5 | 213 | R1 | 5 | 39042 | 9.81 | 27% | 9.49 | −0.12 | 12.72 (30) | 12.04 (23) | 10.00 (6) | 6.28 (0) |
| 4.5 | 213 | R2 | 3 | 39049 | 10.49 | 38% | 10.58 | −0.15 | 11.01 (21) | 13.13 (30) | 11.89 (22) | 8.17 (3) |
| 4.5 | 213 | R2 | 4 | 39068 | 10.63 | 42% | 11.84 | −0.31 | 13.64 (37) | 14.17 (39) | 13.19 (30) | 8.55 (2) |
| 4.5 | 213 | R2 | 5 | 39079 | 11.92 | 48% | 12.09 | −0.09 | 14.72 (43) | 13.85 (36) | 14.34 (40) | 9.70 (6) |
| 4.5 | 213 | R3 | 3 | 39083 | 11.48 | 48% | 11.79 | −0.26 | 13.62 (33) | 14.00 (36) | 12.84 (29) | 7.42 (2) |
| 4.5 | 213 | R3 | 4 | 39097 | 10.98 | 40% | 11.16 | −0.28 | 11.91 (25) | 12.34 (24) | 7.98 (6) | 8.80 (3) |
| 4.5 | 213 | R3 | 5 | 39114 | 10.59 | 31% | 11.48 | −0.16 | 13.59 (38) | 12.51 (25) | 10.61 (13) | 7.61 (0) |
| 4.5 | 214 | R0 | — | 39182 | 12.91 | 65% | 12.80 | −0.11 | 14.38 (40) | 14.58 (43) | 13.48 (32) | 9.61 (3) |
| 4.5 | 214 | R1 | 3 | 39195 | 13.63 | 79% | 13.84 | −0.20 | 14.65 (44) | 14.90 (45) | 14.32 (41) | 7.86 (1) |
| 4.5 | 214 | R1 | 4 | 39200 | 9.91 | 25% | 10.51 | −0.19 | 13.04 (29) | 12.37 (26) | 9.59 (18) | 7.44 (1) |
| 4.5 | 214 | R1 | 5 | 39207 | 11.94 | 54% | 12.29 | −0.08 | 14.62 (43) | 14.10 (41) | 14.00 (35) | 6.41 (0) |
| 4.5 | 214 | R2 | 3 | 39211 | 11.29 | 38% | 10.74 | −0.07 | 12.21 (33) | 12.17 (28) | 8.53 (11) | 8.86 (6) |
| 4.5 | 214 | R2 | 4 | 39215 | 11.68 | 44% | 12.30 | −0.05 | 14.05 (35) | 14.61 (41) | 14.22 (39) | 6.92 (0) |
| 4.5 | 214 | R2 | 5 | 39219 | 10.68 | 35% | 11.21 | −0.09 | 13.55 (30) | 13.74 (33) | 13.79 (36) | 6.50 (0) |
| 4.5 | 214 | R3 | 3 | 39223 | 13.10 | 58% | 13.46 | −0.20 | 14.51 (40) | 14.20 (40) | 14.26 (38) | 7.28 (1) |
| 4.5 | 214 | R3 | 4 | 39227 | 12.87 | 56% | 12.65 | −0.17 | 14.38 (42) | 14.40 (41) | 13.13 (29) | 8.22 (1) |
| 4.5 | 214 | R3 | 5 | 39235 | 13.23 | 71% | 13.24 | −0.11 | 14.30 (41) | 14.60 (44) | 13.74 (34) | 9.51 (2) |
| 4.5 | 215 | R0 | — | 39311 | 11.38 | 40% | 11.64 | −0.16 | 14.06 (36) | 14.19 (40) | 11.19 (20) | 6.68 (0) |
| 4.5 | 215 | R1 | 3 | 39319 | 11.72 | 44% | 11.65 | −0.17 | 14.52 (42) | 14.56 (45) | 11.68 (24) | 5.97 (0) |
| 4.5 | 215 | R1 | 4 | 39337 | 11.06 | 38% | 11.20 | −0.16 | 13.65 (35) | 13.84 (33) | 11.73 (19) | 7.81 (0) |
| 4.5 | 215 | R1 | 5 | 39357 | 10.19 | 33% | 10.89 | −0.10 | 13.54 (35) | 14.09 (35) | 12.52 (25) | 7.15 (0) |
| 4.5 | 215 | R2 | 3 | 39386 | 9.07 | 15% | 9.84 | −0.07 | 11.07 (15) | 12.01 (27) | 11.64 (21) | 7.36 (1) |
| 4.5 | 215 | R2 | 4 | 39397 | 11.41 | 50% | 12.23 | −0.19 | 14.07 (41) | 13.55 (35) | 13.11 (30) | 10.14 (6) |
| 4.5 | 215 | R2 | 5 | 39403 | 9.28 | 23% | 10.02 | −0.28 | 11.67 (22) | 11.98 (26) | 9.27 (12) | 6.24 (0) |
| 4.5 | 215 | R3 | 3 | 39410 | 12.51 | 65% | 13.16 | −0.26 | 14.75 (44) | 14.78 (46) | 14.38 (42) | 8.28 (2) |
| 4.5 | 215 | R3 | 4 | 39416 | 10.63 | 31% | 10.64 | −0.26 | 12.98 (28) | 12.80 (28) | 10.36 (6) | 7.93 (2) |
| 4.5 | 215 | R3 | 5 | 39461 | 11.55 | 50% | 11.91 | −0.17 | 13.71 (36) | 14.07 (39) | 12.32 (27) | 7.60 (0) |
| 4.0 | 211 | R0 | — | 38710 | 12.74 | 60% | 11.77 | +0.01 | 14.21 (40) | 14.73 (44) | 12.78 (32) | 9.27 (4) |
| 4.0 | 211 | R1 | 3 | 38714 | 13.23 | 73% | 12.88 | −0.15 | 14.88 (47) | 14.42 (42) | 14.52 (42) | 9.31 (4) |
| 4.0 | 211 | R1 | 4 | 38728 | 9.35 | 21% | 9.01 | −0.07 | 10.89 (15) | 10.54 (12) | 9.18 (7) | 7.79 (0) |
| 4.0 | 211 | R1 | 5 | 38735 | 11.11 | 29% | 10.59 | −0.03 | 12.74 (32) | 12.55 (30) | 7.06 (3) | 7.37 (2) |
| 4.0 | 211 | R2 | 3 | 38750 | 8.16 | 13% | 8.26 | −0.02 | 11.04 (15) | 9.78 (8) | 9.97 (15) | 6.95 (0) |
| 4.0 | 211 | R2 | 4 | 38758 | 11.57 | 46% | 10.66 | −0.18 | 13.60 (35) | 12.64 (33) | 11.53 (23) | 7.27 (2) |
| 4.0 | 211 | R2 | 5 | 38766 | 7.92 | 8% | 8.30 | −0.04 | 10.51 (9) | 10.45 (9) | 9.19 (6) | 7.72 (0) |
| 4.0 | 211 | R3 | 3 | 38778 | 10.08 | 27% | 10.10 | −0.05 | 10.99 (20) | 11.67 (23) | 7.29 (4) | 6.65 (0) |
| 4.0 | 211 | R3 | 4 | 38783 | 8.77 | 2% | 8.34 | +0.10 | 9.65 (0) | 9.26 (2) | 9.87 (10) | 6.81 (0) |
| 4.0 | 211 | R3 | 5 | 38791 | 10.37 | 25% | 10.74 | −0.10 | 13.57 (34) | 13.75 (32) | 14.03 (33) | 7.19 (0) |
| 4.0 | 212 | R0 | — | 38909 | 8.17 | 8% | 9.04 | −0.04 | 11.77 (19) | 10.53 (18) | 10.59 (17) | 7.18 (0) |
| 4.0 | 212 | R1 | 3 | 38918 | 11.65 | 48% | 11.69 | −0.14 | 13.58 (31) | 13.40 (31) | 11.15 (11) | 5.05 (0) |
| 4.0 | 212 | R1 | 4 | 38923 | 10.29 | 27% | 10.32 | −0.11 | 10.05 (12) | 11.03 (19) | 8.48 (8) | 6.31 (0) |
| 4.0 | 212 | R1 | 5 | 38928 | 8.05 | 17% | 8.67 | −0.05 | 10.78 (21) | 9.26 (14) | 5.80 (0) | 6.41 (1) |
| 4.0 | 212 | R2 | 3 | 38933 | 8.36 | 8% | 7.82 | −0.00 | 9.34 (6) | 10.12 (9) | 8.70 (5) | 7.48 (0) |
| 4.0 | 212 | R2 | 4 | 38938 | 8.49 | 13% | 8.79 | −0.03 | 11.33 (17) | 11.84 (18) | 10.28 (14) | 8.07 (2) |
| 4.0 | 212 | R2 | 5 | 38949 | 9.13 | 10% | 8.74 | −0.10 | 11.21 (14) | 11.76 (15) | 10.63 (22) | 5.82 (0) |
| 4.0 | 212 | R3 | 3 | 38953 | 8.60 | 19% | 9.37 | −0.15 | 12.90 (29) | 13.24 (30) | 12.57 (17) | 6.18 (0) |
| 4.0 | 212 | R3 | 4 | 38957 | 9.09 | 13% | 8.58 | −0.04 | 10.14 (12) | 10.33 (10) | 9.05 (7) | 6.39 (0) |
| 4.0 | 212 | R3 | 5 | 39000 | 9.37 | 15% | 9.42 | −0.08 | 10.98 (14) | 11.60 (19) | 11.51 (15) | 6.92 (0) |
| 4.0 | 213 | R0 | — | 39122 | 9.82 | 25% | 9.95 | −0.12 | 12.90 (27) | 12.54 (26) | 11.27 (17) | 6.85 (0) |
| 4.0 | 213 | R1 | 3 | 39128 | 11.33 | 40% | 11.69 | −0.27 | 14.68 (41) | 13.96 (39) | 13.46 (30) | 8.96 (4) |
| 4.0 | 213 | R1 | 4 | 39133 | 10.43 | 25% | 10.85 | −0.07 | 13.64 (33) | 13.70 (35) | 10.74 (20) | 8.84 (2) |
| 4.0 | 213 | R1 | 5 | 39141 | 9.30 | 29% | 9.68 | −0.10 | 13.60 (35) | 12.89 (30) | 12.62 (24) | 6.80 (0) |
| 4.0 | 213 | R2 | 3 | 39145 | 9.19 | 17% | 9.33 | −0.12 | 10.75 (15) | 10.60 (11) | 7.73 (9) | 7.34 (1) |
| 4.0 | 213 | R2 | 4 | 39149 | 12.52 | 60% | 12.42 | −0.19 | 14.52 (43) | 14.82 (44) | 12.61 (28) | 8.36 (4) |
| 4.0 | 213 | R2 | 5 | 39156 | 10.65 | 33% | 10.40 | −0.16 | 11.31 (22) | 11.89 (25) | 8.12 (11) | 7.62 (1) |
| 4.0 | 213 | R3 | 3 | 39160 | 8.18 | 8% | 8.03 | −0.18 | 8.92 (5) | 9.65 (9) | 8.81 (8) | 6.21 (0) |
| 4.0 | 213 | R3 | 4 | 39169 | 11.07 | 31% | 10.95 | −0.17 | 12.80 (24) | 12.30 (19) | 10.19 (15) | 7.41 (0) |
| 4.0 | 213 | R3 | 5 | 39173 | 10.96 | 31% | 11.20 | −0.20 | 13.76 (34) | 13.74 (34) | 13.33 (32) | 7.17 (1) |
| 4.0 | 214 | R0 | — | 39241 | 11.29 | 44% | 11.66 | −0.07 | 14.00 (36) | 12.87 (26) | 11.62 (17) | 7.58 (1) |
| 4.0 | 214 | R1 | 3 | 39249 | 13.00 | 69% | 13.35 | −0.11 | 14.63 (40) | 14.75 (45) | 13.60 (26) | 5.39 (0) |
| 4.0 | 214 | R1 | 4 | 39253 | 9.75 | 19% | 10.20 | −0.10 | 12.19 (21) | 12.85 (24) | 10.09 (8) | 8.38 (4) |
| 4.0 | 214 | R1 | 5 | 39258 | 8.77 | 15% | 9.03 | −0.04 | 10.61 (9) | 11.10 (17) | 10.46 (19) | 5.18 (0) |
| 4.0 | 214 | R2 | 3 | 39262 | 8.71 | 13% | 9.10 | −0.04 | 10.34 (11) | 9.83 (10) | 8.76 (10) | 7.47 (0) |
| 4.0 | 214 | R2 | 4 | 39271 | 8.09 | 2% | 8.00 | −0.01 | 9.56 (4) | 9.03 (1) | 8.99 (2) | 6.14 (0) |
| 4.0 | 214 | R2 | 5 | 39280 | 10.40 | 35% | 10.94 | −0.08 | 13.57 (31) | 13.92 (30) | 13.03 (27) | 8.41 (0) |
| 4.0 | 214 | R3 | 3 | 39289 | 10.73 | 27% | 11.72 | −0.09 | 13.31 (32) | 13.69 (32) | 13.24 (26) | 6.33 (0) |
| 4.0 | 214 | R3 | 4 | 39297 | 10.99 | 31% | 11.48 | −0.10 | 13.65 (30) | 13.76 (30) | 12.31 (21) | 8.03 (0) |
| 4.0 | 214 | R3 | 5 | 39304 | 10.97 | 31% | 11.75 | −0.18 | 14.03 (37) | 14.18 (35) | 12.57 (21) | 6.65 (0) |
| 4.0 | 215 | R0 | — | 39468 | 8.11 | 8% | 8.83 | −0.12 | 10.86 (8) | 12.18 (18) | 9.32 (13) | 7.33 (0) |
| 4.0 | 215 | R1 | 3 | 39479 | 9.68 | 23% | 10.54 | −0.20 | 13.37 (31) | 13.53 (33) | 13.87 (35) | 8.91 (2) |
| 4.0 | 215 | R1 | 4 | 39488 | 8.37 | 6% | 8.75 | −0.10 | 10.62 (18) | 10.51 (13) | 8.33 (8) | 6.71 (0) |
| 4.0 | 215 | R1 | 5 | 39498 | 7.51 | 4% | 8.21 | −0.02 | 10.13 (8) | 10.93 (11) | 6.87 (1) | 6.49 (0) |
| 4.0 | 215 | R2 | 3 | 39505 | 6.53 | 0% | 7.41 | −0.10 | 9.06 (0) | 9.61 (5) | 8.73 (5) | 6.38 (0) |
| 4.0 | 215 | R2 | 4 | 39509 | 9.61 | 19% | 9.68 | −0.18 | 12.85 (29) | 12.78 (25) | 12.44 (26) | 7.81 (0) |
| 4.0 | 215 | R2 | 5 | 39520 | 7.49 | 2% | 7.58 | −0.12 | 7.38 (4) | 9.86 (6) | 5.58 (1) | 4.72 (0) |
| 4.0 | 215 | R3 | 3 | 39530 | 7.25 | 8% | 7.82 | −0.06 | 10.27 (3) | 10.18 (5) | 7.48 (5) | 5.97 (0) |
| 4.0 | 215 | R3 | 4 | 39534 | 8.03 | 10% | 8.29 | −0.17 | 10.28 (15) | 10.46 (14) | 7.64 (7) | 7.38 (1) |
| 4.0 | 215 | R3 | 5 | 39540 | 7.44 | 4% | 6.59 | −0.16 | 8.94 (2) | 8.66 (1) | 8.96 (6) | 6.06 (0) |
