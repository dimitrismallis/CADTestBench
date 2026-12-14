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
        # --- Parameters (mm) ---
        length = 160.0                 # distance between the centers of the end circles
        handle_w = 22.0                # rectangle (handle) width
        end_d_small = 32.0             # OD of smaller end
        end_d_large = 38.0             # OD of larger end
        thickness = 10.0               # part thickness (Z)
    
        hole_d_small = 16.0            # through hole diameter (small end)
        hole_d_large = 19.0            # through hole diameter (large end)
    
        if end_d_small <= handle_w or end_d_large <= handle_w:
            raise ValueError("End circle diameters must be larger than the rectangle width.")
    
        # End centers along X
        xL = -length / 2.0
        xR =  length / 2.0
    
        rS = end_d_small / 2.0
        rL = end_d_large / 2.0
    
        # Rectangle should connect tangentially between circles
        rect_len = length - (rS + rL)
        if rect_len <= 0:
            raise ValueError("Length too short relative to end diameters.")
    
        # Rectangle center shifts due to unequal radii
        rect_cx = (xL + rS + xR - rL) / 2.0
    
        # --- Build as 3D unions (robust) ---
        rect_solid = (
            cq.Workplane("XY")
            .center(rect_cx, 0)
            .rect(rect_len, handle_w)
            .extrude(thickness)
        )
    
        left_end = (
            cq.Workplane("XY")
            .center(xL, 0)
            .circle(rS)
            .extrude(thickness)
        )
    
        right_end = (
            cq.Workplane("XY")
            .center(xR, 0)
            .circle(rL)
            .extrude(thickness)
        )
    
        body = rect_solid.union(left_end).union(right_end)
    
        # --- Cut holes through each end ---
        body = (
            body.faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(xL, 0)])
            .hole(hole_d_small)
        )
    
        body = (
            body.faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(xR, 0)])
            .hole(hole_d_large)
        )
    
        return body
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997229/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997229/gpt_generated.step')
