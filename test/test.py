from src.mapf_utils import DMG_TYPE
from src.mapf_instance import MAPFInstance
from src.solver.solver import Solver
from src.check_actions import check_valid_actions
from src.visualization import visualize

instance = MAPFInstance(max_timestep=500,
                        hazard_config_name="Slowfire",
                        dmg_type=DMG_TYPE.LINEAR,
                        num_agents=5,
                        space_name="random-32-32-10",
                        scene_name="random-32-32-10-even-1",
                        hazard_seed=0)

solver = Solver(instance, seed=2)
visualize(instance)
actions = solver.compute_actions()
check_valid_actions(actions, instance)
instance.step(solver.compute_actions())
visualize(instance)