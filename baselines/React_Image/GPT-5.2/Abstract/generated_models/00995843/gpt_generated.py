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
        # Parameters (mm)
        r1 = 20.0          # base cylinder radius
        h1 = 30.0          # base cylinder height
        r2 = r1 / 2.0      # top cylinder radius (half of base)
        h2 = 12.0          # top cylinder height (smaller than base)
    
        # Base cylinder
        result = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # Top tier cylinder, centered on the same axis
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(r2)
            .extrude(h2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995843/gpt_generated.step')
