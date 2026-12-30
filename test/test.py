from src.mapf_instance import MAPFInstance
from src.hazard_config import HazardConfig
from src.mapf_instance import DMG_TYPE
from src.space import Space
from src.scene import Scene
from src.solver.solver import Solver

config = HazardConfig("NoHazard")
space = Space("test-8-8")
scene = Scene("test-8-8-even-1")

instance = MAPFInstance(
    max_timestep=500,
    hazard_config=config,
    dmg_type=DMG_TYPE.LINEAR,
    num_agents=9,
    space=space,
    scene=scene,
    hazard_seed=0
)

solver = Solver(
    instance=instance,
    w=10
)

solver.solve(verbose=False, vis_env=True)
