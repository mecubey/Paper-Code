from src.mapf_instance import MAPFInstance
from src.hazard_config import HazardConfig
from src.mapf_instance import DMG_TYPE
from src.space import Space
from src.scene import Scene
from src.pymoo_interface import run_windowed_mapf

config = HazardConfig("NoHazard")
space = Space("test-8-8")
scene = Scene("test-8-8-even-1")

instance = MAPFInstance(max_timestep=500,
                        hazard_config=config,
                        dmg_type=DMG_TYPE.LINEAR,
                        num_agents=4,
                        space=space,
                        scene=scene,
                        hazard_seed=0)

run_windowed_mapf(
    instance=instance,
    w=10,
    pop_size=50,
    n_generations=100,
    seed=42,
    verbose=True
)