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
        length = 1.5
        width = 1.02857
        height = 0.17143
    
        hole_d = 0.095635
        inset_x = 0.263507  # inset along length (X)
        inset_y = 0.219429  # inset along width  (Y)
    
        # Base block (centered at origin)
        result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # Hole center positions relative to center
        x = length / 2 - inset_x
        y = width / 2 - inset_y
        pts = [(-x, -y), (-x, y), (x, -y), (x, y)]
    
        # Drill holes from top face
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)  # through-hole since no depth provided
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00006578/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00006578/gpt_generated.step')
