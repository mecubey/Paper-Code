from dataclasses import dataclass
from .mapf_utils import (HAZARD_CONFIGS,
                         MAX_DMG,
                         BASE_DMG,
                         DMG_TYPE)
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
            f_dec_coeff=cfg["f_dec_coeff"],
            growth_time=cfg["growthTime"],
            stable_time=cfg["stableTime"]
        )

    def calc_inc_dmg(self, type: DMG_TYPE, current_dmg: float):
        match type:
            case DMG_TYPE.LINEAR:
                return min(MAX_DMG, current_dmg+self.f_inc_coeff[0])
            case DMG_TYPE.EXPONENTIAL:
                return min(MAX_DMG, current_dmg*(1+self.f_inc_coeff[1]))
            case _:
                raise SyntaxError("No known damage increase function found!")

    def calc_dec_dmg(self, type: DMG_TYPE, current_dmg: float):
        match type:
            case DMG_TYPE.LINEAR:
                return max(BASE_DMG, current_dmg-self.f_dec_coeff[0])
            case DMG_TYPE.EXPONENTIAL:
                return max(BASE_DMG, current_dmg*(1-self.f_dec_coeff[1]))
            case _:
                raise SyntaxError("No known damage decrease function found!")