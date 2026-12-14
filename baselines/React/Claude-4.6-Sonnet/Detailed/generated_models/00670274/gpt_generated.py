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
        # Main dimensions
        length = 0.333015
        width = 0.908225
        height = 0.006055
    
        # Corner cutout dimensions
        cut_size = 0.090822
    
        # Create the main rectangular box centered at origin
        result = cq.Workplane("XY").box(length, width, height)
    
        # The box is centered at origin, so corners are at:
        # (±length/2, ±width/2)
        # Each corner cutout is cut_size x cut_size
        # We need to position each cutout so it aligns with the corner
    
        # Corner positions (center of each cutout square)
        # For a corner at (+length/2, +width/2), the cutout center is at:
        # (length/2 - cut_size/2, width/2 - cut_size/2)
    
        half_l = length / 2
        half_w = width / 2
        half_c = cut_size / 2
    
        corners = [
            ( half_l - half_c,  half_w - half_c),
            (-half_l + half_c,  half_w - half_c),
            ( half_l - half_c, -half_w + half_c),
            (-half_l + half_c, -half_w + half_c),
        ]
    
        # Cut each corner
        for (cx, cy) in corners:
            cutter = cq.Workplane("XY").box(cut_size, cut_size, height).translate((cx, cy, 0))
            result = result.cut(cutter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670274/gpt_generated.stl')
