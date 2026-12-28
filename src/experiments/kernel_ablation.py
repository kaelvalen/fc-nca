"""Constraints x learned fire kernels: where does the advantage of FC-NCA come from? (amendment 15)

The registered study has FC-NCA (constraints and 8 learned fire kernels) and the unconstrained NCA
(neither). This adds the two missing cells with the registered shared setting, the same 5 seeds and the
same 32 test scenarios:

  fc4    constraints, no learned kernels (the first FC-NCA, 15,048 parameters)
  unc8   learned kernels, no constraints (FC-NCA with the unconstrained update, 16,144 parameters)

Effects are differences in regret, positive when a component lowers regret, averaged over the two levels of
the other component and over both treatments, per scenario.

Usage:
  uv run python -m src.experiments.kernel_ablation train --sim base
  uv run python -m src.experiments.kernel_ablation plan --sim base [--smoke]
  uv run python -m src.experiments.kernel_ablation compare --sim base
Checkpoints go next to the registered ones (outputs/planning/<sim>/<model>), results to
results/planning/<sim>_exploitation_ablation.csv and <sim>_ablation_effects.csv.
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd
import torch
from scipy import stats

from src.experiments import exploitation as ex
from src.experiments.exploitation_stats import holm
from src.experiments.rebuttal_round4 import _train_synthetic_generic
from src.experiments.train_planning_models import (
    MODELS,
    OUT,
    SEEDS,
    load_config,
    make_split,
)
from src.models.fc_nca import FuelConservingNCA
from src.models.fc_nca_v2 import FuelConservingNCA8Fire

NEW = {
    "fc4": lambda: FuelConservingNCA(4, 6, (128, 64)),
    "unc8": lambda: FuelConservingNCA8Fire(
        4, 6, (128, 64), fire_eps=1.0e-2, use_physics_constraint=False
    ),
}
# exploitation._load reads this dict; adding here keeps the registered default model lists unchanged.
MODELS.update(NEW)


def train(sim: str, seeds: list[int]) -> None:
    cfg = load_config()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    data = make_split(cfg, sim, "train", device, p_t0=0.25)
    val = make_split(cfg, sim, "val", device)
    for name in NEW:
        for seed in seeds:
            start = time.perf_counter()
            _train_synthetic_generic(
                MODELS[name], name, cfg, data, val, OUT / sim / name / f"seed_{seed}", device, seed
            )
            print(f"{sim} {name} {seed}: {time.perf_counter() - start:.0f}s", flush=True)


def _cells(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Mean regret per `by` (scenario or seed) and model, over seeds or scenarios and both treatments."""
    return df.groupby([by, "model"]).regret.mean().unstack("model")


def _contrasts(m: pd.DataFrame) -> dict[str, pd.Series]:
    return {
        "constraints": ((m.unc8 - m.fc8) + (m.unc - m.fc4)) / 2,
        "kernels": ((m.fc4 - m.fc8) + (m.unc - m.unc8)) / 2,
        "interaction": (m.unc - m.unc8) - (m.fc4 - m.fc8),
    }


def _wilcoxon(x: pd.Series) -> float:
    return 1.0 if np.allclose(x, 0) else float(stats.wilcoxon(x).pvalue)


def effects(df: pd.DataFrame) -> pd.DataFrame:
    by_scenario = _contrasts(_cells(df, "scenario"))
    by_seed = _contrasts(_cells(df, "seed"))
    rows = [
        dict(
            effect=k,
            diff=float(v.mean()),
            p=_wilcoxon(v),
            p_seed=float(stats.ttest_1samp(by_seed[k], 0).pvalue),
            seeds_positive=int((by_seed[k] > 0).sum()),
            n=len(v),
        )
        for k, v in by_scenario.items()
    ]
    out = pd.DataFrame(rows)
    main = out.effect != "interaction"
    out["p_holm"] = float("nan")
    out.loc[main, "p_holm"] = holm(out.loc[main, "p"].to_numpy())
    return out


def compare(sim: str) -> pd.DataFrame:
    old = pd.read_csv(f"results/planning/{sim}_exploitation.csv")
    new = pd.read_csv(f"results/planning/{sim}_exploitation_ablation.csv")
    df = pd.concat([old[old.model.isin(["fc8", "unc"])], new])
    print(df.groupby(["model", "treatment"]).regret.mean().unstack().round(3))
    out = effects(df).assign(sim=sim)
    for treatment, g in df.groupby("treatment"):  # reported beside it, not tested
        e = effects(g).set_index("effect")["diff"]
        out[f"diff_{treatment}"] = out.effect.map(e)
    out.to_csv(f"results/planning/{sim}_ablation_effects.csv", index=False)
    df.groupby("model").regret.mean().rename("regret").to_csv(f"results/planning/{sim}_ablation_cells.csv")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["train", "plan", "compare"])
    parser.add_argument("--sim", choices=["base", "heat"], required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    parser.add_argument("--smoke", action="store_true", help="1 scenario, 4 generations")
    args = parser.parse_args()
    if args.mode == "train":
        train(args.sim, args.seeds)
    elif args.mode == "plan":
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        first, count, gens, tag = ex.TEST_SEED, 32, ex.GENS, "_ablation"
        if args.smoke:
            first, count, gens, tag = ex.SMOKE_SEED, 1, 4, "_ablation_smoke"
        ex.run(args.sim, device, gens, list(NEW), args.seeds, first, count, tag)
    else:
        print(compare(args.sim).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
