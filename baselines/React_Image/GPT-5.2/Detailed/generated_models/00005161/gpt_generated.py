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
        d1 = 0.38527
        h1 = 0.256849
    
        d2 = 0.256849
        h2 = 0.493151
    
        r1 = d1 / 2.0
        r2 = d2 / 2.0
    
        # First cylinder: base at Z=0, extends upward
        base_cyl = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # Second cylinder: connected coaxially, starting at top of first cylinder
        top_cyl = base_cyl.faces(">Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(h2)
    
        return top_cyl
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00005161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00005161/gpt_generated.step')
