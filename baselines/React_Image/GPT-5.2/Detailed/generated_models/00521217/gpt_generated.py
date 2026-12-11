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
        # Parameters (units as provided)
        d1 = 0.059646
        h1 = 0.750036
    
        d2 = d1 / 2.0
        h2 = h1 * 5.0
    
        r1 = d1 / 2.0
        r2 = d2 / 2.0
    
        # Main cylinder: base at Z=0, extruded upward
        main = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # Smaller, longer cylinder: on the bottom face, extruded downward
        model = main.faces("<Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(-h2)
    
        return model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521217/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521217/gpt_generated.step')
