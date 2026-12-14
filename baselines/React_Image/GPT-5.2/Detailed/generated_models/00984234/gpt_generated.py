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
        L = 0.982759      # overall length (X)
        W = 0.124138      # overall width  (Y)
        cut_L = 0.444828  # cutout length in X
        cut_W = W         # stated "same width as main rectangle" is ambiguous w.r.t. corner cuts
        H = 0.827586      # extrusion height (Z)
        z_adjust = 0.077586
    
        # Interpret "corner" cutouts as occupying the bottom side in Y, not the full width.
        # Use half-width cut in Y so corners are removed while leaving material above.
        cut_W = W / 2.0
    
        # Base prism
        part = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # Cutters: two prisms located at bottom-left and bottom-right corners of the footprint
        left_center_x = -L/2 + cut_L/2
        right_center_x = L/2 - cut_L/2
        bottom_center_y = -W/2 + cut_W/2  # near Y-min edge
    
        cutters = (
            cq.Workplane("XY")
            .pushPoints([(left_center_x, bottom_center_y), (right_center_x, bottom_center_y)])
            .rect(cut_L, cut_W)
            .extrude(H)
        )
    
        part = part.cut(cutters)
    
        # Adjust height by translating +Z
        part = part.translate((0, 0, z_adjust))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00984234/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00984234/gpt_generated.step')
