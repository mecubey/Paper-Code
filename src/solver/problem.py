from pymoo.core.problem import ElementwiseProblem
from src.mapf_instance import MAPFInstance
from random import Random
from .evaluate import fitness

class MapfProblem(ElementwiseProblem):
    def __init__(self, instance: MAPFInstance, w: int, rng: Random):
        super().__init__(n_var=1, n_obj=3)

        self.rng = rng
        self.instance = instance
        self.w = w

    def _evaluate(self, x, out, **kwargs):
        individual = x[0]

        out["F"] = fitness(
            individual,
            self.instance.dist_tables
        )
