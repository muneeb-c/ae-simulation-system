from ae_sim.models.full_ae.params import FullAEParams
from ae_sim.models.full_ae.model import single_run

params = FullAEParams()
results = single_run(params)
print(results)