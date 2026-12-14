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
        # Base dimensions
        base_length = 1.48234
        base_width = 0.413495
        base_height = 0.039009
    
        # Right cutout dimensions and position
        right_cutout_length = 0.147465
        right_cutout_width = 0.183609
        right_cutout_pos = 0.115044
    
        # Left cutout dimensions and position
        left_cutout_length = 0.320737  # 3 times right cutout length
        left_cutout_width = 0.187173
        left_cutout_pos = 0.101171
    
        # Create base rectangle and extrude
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Add right cutout (position from right edge)
        right_cutout_x = (base_length/2) - right_cutout_pos - (right_cutout_length/2)
        base = base.faces(">Z").workplane()\
                   .transformed(offset=(right_cutout_x, 0, 0))\
                   .rect(right_cutout_length, right_cutout_width)\
                   .cutThruAll()
    
        # Add left cutout (position from left edge)
        left_cutout_x = -(base_length/2) + left_cutout_pos + (left_cutout_length/2)
        base = base.faces(">Z").workplane()\
                   .transformed(offset=(left_cutout_x, 0, 0))\
                   .rect(left_cutout_length, left_cutout_width)\
                   .cutThruAll()
    
        # Adjust position: move in X-axis and center vertically
        x_adjust = 0.008832
        z_adjust = base_height/2
        result = base.translate((x_adjust, 0, z_adjust))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00999126/gpt_generated.stl')
