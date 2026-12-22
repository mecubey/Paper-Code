from dataclasses import dataclass
from .mapf_utils import (HAZARD_CONFIGS,
                         MAX_DMG,
                         BASE_DMG,
                         DMG_TYPE)
import yaml

@dataclass
class HazardConfig:
    def __init__(self, name: str):
        with HAZARD_CONFIGS.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    
            if name not in data:
                raise ValueError(f"Config '{name}' not found!")
    
            cfg = data[name]

            self.name: str = name
            self.spawn_prob: float = cfg["spawnProb"]
            self.base_stuck_prob: float = cfg["baseStuckProb"]
            self.dir_spread_probs: list[float] = cfg["dirSpreadProbs"]
            self.f_inc_coeff: list[float] = cfg["f_inc_coeff"]
            self.f_dec_coeff: list[float] = cfg["f_dec_coeff"]
            self.growth_time: int = cfg["growthTime"]
            self.stable_time: int = cfg["stableTime"]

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