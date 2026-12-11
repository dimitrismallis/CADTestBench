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
        # --- Parameters (given, in "units") ---
        L = 0.848067        # rectangle length
        W = 0.197368        # rectangle width
    
        d_small = 0.157782  # end circle diameter (smaller)
        d_large = 0.196626  # end circle diameter (larger)
    
        d_hole_small = 0.094737
        d_hole_large = 0.094737
    
        thickness = 0.05    # not specified; chosen reasonable thickness
    
        r_s = d_small / 2.0
        r_l = d_large / 2.0
    
        # End circle centers at the rectangle ends
        x_left = -L / 2.0
        x_right = L / 2.0
    
        # Construct a single closed outline:
        # Start at top of left circle, go around left half, then to right, around right half, and back.
        profile = (
            cq.Workplane("XY")
            .moveTo(x_left, r_s)  # top of left circle
            # left semicircle (top -> bottom) around center (x_left, 0)
            .threePointArc((x_left - r_s, 0.0), (x_left, -r_s))
            # bottom connecting line to bottom of right circle
            .lineTo(x_right, -r_l)
            # right semicircle (bottom -> top) around center (x_right, 0)
            .threePointArc((x_right + r_l, 0.0), (x_right, r_l))
            # top connecting line back to start
            .lineTo(x_left, r_s)
            .close()
        )
    
        body = profile.extrude(thickness)
    
        # Cut holes through both ends
        result = (
            body.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([(x_left, 0.0), (x_right, 0.0)])
            .hole(d_hole_small)  # both holes same diameter per prompt
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997229/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997229/gpt_generated.step')
