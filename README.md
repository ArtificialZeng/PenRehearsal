# PenRehearsal

[简体中文](README.zh-CN.md) · [Watch the two drops · 27 s](https://raw.githubusercontent.com/ArtificialZeng/PenRehearsal/main/replay.mp4) · [105-line planner](rehearse.py) · [384 paired trials](paired.csv) · [Verify offline](verify.py)

**One noisy reading. A 22-joint hand. A full minute without dropping the pen.**

On drop **845241**, the pen hit the floor after **0.515 s** with the original controller. Shifting the same motion by **40 ms** kept the pen spinning for all 60 seconds and scored **30.72 effective turns**. On drop **845231**, all seven short forecasts favored a candidate that dropped the pen after **35.78 s**. The original controller passed that time. Both trials are in the [replay](replay.mp4).

[![Paired MuJoCo replay at 0.68 seconds. The baseline on the left has dropped the pen. The planner on the right still holds it.](845241_at_136.png)](https://raw.githubusercontent.com/ArtificialZeng/PenRehearsal/main/replay.mp4)

## How often did it help?

We reran [Jiayi Weng’s 365-byte controller](https://github.com/Trinkle23897/beating-neural-nets/tree/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree) and our extension on identical drops with the original CPU evaluator. A pass requires touching the pen, keeping it off the floor for 60 seconds and completing at least 10 effective net turns.

| CPU MuJoCo test | Original | PenRehearsal | Rescued | Lost | Paired p |
|---|---:|---:|---:|---:|---:|
| Author’s 128 drops | 111 (86.72%) | 114 (89.06%) | 6 | 3 | 0.508 |
| Additional 256 drops | 222 (86.72%) | 241 (94.14%) | 23 | 4 | 0.000311 |

The published set alone gives inconclusive evidence. On our additional set, failures fell from **34 to 15** (−55.88%). Both sets use the same nominal pen and drop distribution. The tests are local self-evaluations. The p-values use the two-sided exact binomial test on discordant pairs. See the [local plan](PLAN.md), [raw scores](raw), [results](report.json) and [official CLI spot checks](official-cli.txt).

The [original article](https://trinkle23897.github.io/beating-neural-nets/#en-appendix-unitree) reports 913/1,024 on different drops. We evaluated the open CPU modification challenge. We reused its motion loop and ran no comparison with neural policies or physical hardware.

## What the planner does

1. Decode the single noisy six-number observation. Construct seven plausible poses around the estimated pen state.
2. Try up to 11 variations of the eight-pose loop, changing the starting phase, adding a pause or briefly scaling joint targets. Test each variation for up to 1.04 simulated seconds per pose in a separate copy of the supplied scene. Stop early when a candidate cannot improve on the best score.
3. Send 30 initial ticks and a repeating 48-tick loop to the evaluator. The hand gets no more observations. [See every forecast for the two examples](examples.json).

There is no training, neural network or gradient descent. We tried hand-written alternatives on [development seeds](dev) before freezing the planner. The trade-off is **planning time**. On 32 separate drops, the median warm CPU time for a decision grew from 0.320 ms to 459.549 ms ([measurements](planning.csv), first 32 data rows). The simulation waits for the decision. Real-time control remains untested.

The planner adds 3,189 source bytes to the 365-byte baseline and reads a 4,351,182-byte scene archive. The optional [332-byte encoding](compact.py) only reproduces the original actions. It contributes no performance gain.

## Reproduce the results

Run `python3 verify.py` from a fresh checkout to check file digests and rebuild both result tables in a temporary directory. It needs only the standard library. This audits existing scores without simulating new drops.

To run the controller, install Python 3.12 and fetch the original challenge files at the pinned revision. The downloader checks [SHA-256 digests](FROZEN.sha256) before the evaluation. Contact dynamics can vary across machines.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python fetch.py
python -B -m unittest -v test_public
python upstream/eval.py upstream/365b.py --seed 845241 --trials 1
python upstream/eval.py rehearse.py --seed 845241 --trials 1
```

For full paired runs, use a new directory. Adjust the worker count to fit your machine.

```sh
mkdir rerun
for policy in upstream/365b.py rehearse.py
do
    name=$(basename "$policy" .py)
    python runner.py "$policy" "rerun/$name-128.csv" --start 845230 --n 128 --jobs 4
    python runner.py "$policy" "rerun/$name-256.csv" --start 179201 --n 256 --jobs 4
done
```

To integrate this controller with the challenge, import `play` from `rehearse` and pass it the six-element observation supplied by the evaluator. It returns `(intro, loop)` in radians at 50 Hz. Use one process per worker because the planner reuses a mutable simulation state.

[License](LICENSE) · [Upstream attribution and scope](NOTICE.md) · [中文实验记录](readout.md)
