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
        length = 60.0   # X direction
        width  = 40.0   # Y direction
        thickness = 3.0 # marginal extrude
        hole_d = 4.0
        edge_margin = 5.0  # distance from outer edges to hole center
    
        # Base plate: rectangle sketch -> extrude
        part = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(thickness)
        )
    
        # Hole near top-right corner (relative to centered plate):
        # top-right corner is at (length/2, width/2)
        hx = length / 2 - edge_margin
        hy = width  / 2 - edge_margin
    
        part = (
            part
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .moveTo(hx, hy)
            .hole(hole_d)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672352/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672352/gpt_generated.step')
