"""2x2 ablation of FC-NCA: constraints x learned fire kernels (amendment 15)."""

import pandas as pd
import torch

from src.models.fc_nca import FuelConservingNCA
from src.models.fc_nca_v2 import FuelConservingNCA8Fire


def test_unconstrained_8fire_has_the_same_parameters_and_checkpoint_keys():
    a = FuelConservingNCA8Fire(4, 6, (128, 64))
    b = FuelConservingNCA8Fire(4, 6, (128, 64), use_physics_constraint=False)
    assert a.count_parameters() == b.count_parameters() == 16144
    assert a.state_dict().keys() == b.state_dict().keys()


def test_unconstrained_8fire_updates_like_the_unconstrained_nca():
    """Same direct update as FuelConservingNCA(use_physics_constraint=False): fuel can grow, fire can start alone."""
    torch.manual_seed(0)
    static, fire, fuel = torch.rand(1, 4, 8, 8), torch.zeros(1, 1, 8, 8), torch.full((1, 1, 8, 8), 0.5)
    for model in (
        FuelConservingNCA8Fire(4, 6, (16,), use_physics_constraint=False),
        FuelConservingNCA(4, 6, (16,), use_physics_constraint=False),
    ):
        with torch.no_grad():
            model.head.weight.zero_()
            model.head.bias.zero_()
            model.head.bias[0], model.head.bias[1] = 0.2, 0.1
        f, u, _ = model.step(static, fire, fuel)
        assert torch.allclose(f, torch.full_like(f, 0.2)) and torch.allclose(u, torch.full_like(u, 0.6))


def test_constrained_8fire_is_unchanged_by_the_option():
    torch.manual_seed(0)
    a = FuelConservingNCA8Fire(4, 6, (16,))
    b = FuelConservingNCA8Fire(4, 6, (16,), use_physics_constraint=True)
    b.load_state_dict(a.state_dict())
    static, fire, fuel = torch.rand(1, 4, 8, 8), torch.rand(1, 1, 8, 8), torch.rand(1, 1, 8, 8)
    for x, y in zip(a.step(static, fire, fuel), b.step(static, fire, fuel)):
        assert torch.equal(x, y)


def test_effects_average_the_two_levels_of_the_other_factor(tmp_path, monkeypatch):
    from src.experiments.kernel_ablation import effects

    regret = {"fc8": 0.03, "fc4": 0.05, "unc8": 0.06, "unc": 0.08}
    rows = [
        dict(sim="base", model=m, seed=s, treatment=t, scenario=c, regret=r + 0.001 * c + 0.0001 * s)
        for m, r in regret.items()
        for s in (42, 43, 44, 45, 46)
        for t in ("firebreak", "thinning")
        for c in range(32)
    ]
    df = pd.DataFrame(rows)
    out = effects(df).set_index("effect")
    # constraints: ((unc8 - fc8) + (unc - fc4)) / 2 = (0.03 + 0.03) / 2
    assert abs(out.loc["constraints", "diff"] - 0.03) < 1e-9
    # kernels: ((fc4 - fc8) + (unc - unc8)) / 2 = (0.02 + 0.02) / 2
    assert abs(out.loc["kernels", "diff"] - 0.02) < 1e-9
    assert abs(out.loc["interaction", "diff"]) < 1e-9
    assert out.loc["constraints", "p_holm"] < 0.05 and out.loc["kernels", "p_holm"] < 0.05
