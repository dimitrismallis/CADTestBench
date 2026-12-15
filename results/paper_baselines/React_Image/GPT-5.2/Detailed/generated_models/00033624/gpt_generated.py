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
        # Parameters (units as given in prompt)
        length = 0.21429
        width = 0.75
        height = 0.21429
    
        hole_d = 0.05371
        edge_to_center = 0.048699  # padding from each end edge to hole center along length
    
        # Hole center positions along X (box is centered at origin)
        x_pos = (length / 2.0) - edge_to_center
        pts = [(-x_pos, 0.0), (x_pos, 0.0)]
    
        result = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)  # through-hole (no depth specified)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00033624/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00033624/gpt_generated.step')
