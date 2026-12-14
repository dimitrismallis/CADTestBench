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
        w = 20.0                 # rectangle width (Y direction)
        l = 5.0 * w              # rectangle length (X direction)
        t = 8.0                  # extrusion thickness (Z direction)
    
        cyl_r = w / 3.0          # cylinder radius ~ 1/3 of rectangle width
        cyl_h = 12.0             # cylinder height above top face
        edge_margin = 0.8        # "very close to the edge" margin
    
        # Base block
        base = cq.Workplane("XY").box(l, w, t, centered=True)
    
        # Place cylinder on the top face, near the +Y edge (one side)
        # Top face workplane is centered at the face; Y edge is at +w/2
        cyl_center_y = (w / 2.0) - cyl_r - edge_margin
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cyl_center_y)
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009998/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009998/gpt_generated.step')
