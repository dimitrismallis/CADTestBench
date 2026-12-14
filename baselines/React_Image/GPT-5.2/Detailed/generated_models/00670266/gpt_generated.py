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
        length = 1.08869
        width = 0.870954
        thickness = 0.108869
    
        fillet_r = 0.217746
    
        hole_d = 0.195965
        hole_r = hole_d / 2.0
    
        x_offset_from_left = 0.228625  # hole center offset from left edge
        y_offset_below_top = hole_r    # "just below top edges" -> tangent to top edge
    
        # Base: rectangle then fillet only the two top corners (positive Y side)
        base = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(thickness)
            .edges("|Z and >Y").fillet(fillet_r)
        )
    
        # Hole: on top face, positioned from left edge and just below top edge
        # With rectangle centered at origin:
        # left edge x = -length/2, top edge y = +width/2
        x_hole = -length / 2.0 + x_offset_from_left
        y_hole = width / 2.0 - y_offset_below_top
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_hole, y_hole)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670266/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670266/gpt_generated.step')
