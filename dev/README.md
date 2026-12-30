# Development notes

Development inputs were ordinary low-numbered seeds. None are in either evaluation range. The exploratory harness dev.py saves a truncated early-motion proxy with early termination, not challenge scores. The data columns are seed, option ID, eye[6], initial position[3], initial axis[3], first contact step, simulated substeps, signed rotation proxy, final position[3] and final axis z. hedge.dat ends with the number of forecasts. These runs used only developer-written tests and the publicly supplied loop, dynamics and poses. There was no fitting of weights, policy gradient, gradient estimation, learning from demonstrations or automatic differentiation.

The development run on seeds 0 through 383 screened catches with an empirical 2.1 s proxy (signed turn < −0.65). It is much shorter than the official test. The phase, hold, smoothing and speed branches are exploratory trials, some targeted the more difficult angles. Seeds and short horizons are contained in the data files and scripts. The final planning method was fixed during this work. Exploratory flights on the unchanged planning method continued after freezing. No further modifications were made. All primary results use full 60 s evaluations with the original evaluator.

To inspect an experiment, copy scripts/* recursively to a new copy of the project root with fetched upstream files beside runner.py. Start from that directory. Examples

    python dev.py upstream/365b.py dev0.dat --n 384 --ticks 105 --jobs 5
    python study.py
    python variants.py
    python catchtest.py
    python trial.py
    python hedge.py
    python accel.py
    python faster.py

Some scripts expect dev0.dat, so run the first command first. Development logs are for auditing decisions. The four formal runs have separate baseline and challenger process logs in this folder. Only data in ../raw are used to compute the headline numbers.
