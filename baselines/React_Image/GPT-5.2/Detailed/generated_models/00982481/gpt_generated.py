import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        base_h = 0.681818
        base_d = 0.681818
        top_h  = 0.252273
        top_d  = 1.5
    
        result = (
            cq.Workplane("XY")
            .circle(base_d / 2.0)
            .extrude(base_h)                     # base cylinder
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(top_d / 2.0)                 # larger circle near top (on top face)
            .extrude(top_h)                      # second cylindrical segment
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00982481/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00982481/gpt_generated.step')
