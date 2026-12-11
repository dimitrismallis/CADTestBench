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
        # Dimensions (units as specified)
        length = 1.0
        width = 0.75
        height = 0.75
    
        cyl_d = 0.5
        cyl_h = height
    
        # Hollow cylinder wall thickness (not specified in prompt; reasonable default)
        wall = 0.05
        r_outer = cyl_d / 2.0
        r_inner = max(r_outer - wall, 0.01)
    
        # Rectangular prism from an extruded rectangle (bottom on XY, extends +Z)
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Hollow cylinder centered on the rectangle, extruded upward from the top face
        result = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(r_outer)
            .circle(r_inner)
            .extrude(cyl_h, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521895/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521895/gpt_generated.step')
