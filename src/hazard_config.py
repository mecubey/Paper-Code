from dataclasses import dataclass
from .mapf_utils import HAZARD_CONFIGS
import yaml

@dataclass
class HazardConfig:
    name: str
    spawn_prob: float
    base_stuck_prob: float
    dir_spread_probs: list[float]
    f_inc_coeff: list[float]
    f_dec_coeff: list[float]
    growth_time: int
    stable_time: int

    @staticmethod
    def from_config(name: str) -> HazardConfig:
        with HAZARD_CONFIGS.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if name not in data:
            raise ValueError(f"Config '{name}' not found!")

        cfg = data[name]

        return HazardConfig(
            name=name,
            spawn_prob=cfg["spawnProb"],
            base_stuck_prob=cfg["baseStuckProb"],
            dir_spread_probs=cfg["dirSpreadProbs"],
            f_inc_coeff=cfg["f_inc_coeff"],
            f_dec_coeff=cfg["f_inc_coeff"],
            growth_time=cfg["growthTime"],
            stable_time=cfg["stableTime"]
        )