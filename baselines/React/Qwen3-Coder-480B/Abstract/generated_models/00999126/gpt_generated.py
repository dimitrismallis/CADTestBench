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
        # Define parameters
        base_height = 10
        base_width = 3 * base_height  # 30
    
        # Cutout parameters
        cutout_width = 1
        right_cutout_height = 2
        left_cutout_height = 3 * right_cutout_height  # 6
    
        # Small extrusion depth
        extrude_depth = 1
    
        # Create base rectangle and extrude it first
        base = cq.Workplane("XY").rect(base_width, base_height).extrude(extrude_depth)
    
        # Create left cutout (on the left edge, centered vertically)
        left_cutout = (cq.Workplane("XY")
                       .center(-base_width/2 + cutout_width/2, 0)
                       .rect(cutout_width, left_cutout_height)
                       .extrude(extrude_depth))
    
        # Create right cutout (on the right edge, centered vertically)
        right_cutout = (cq.Workplane("XY")
                        .center(base_width/2 - cutout_width/2, 0)
                        .rect(cutout_width, right_cutout_height)
                        .extrude(extrude_depth))
    
        # Cut the cutouts from the base
        result = base.cut(left_cutout).cut(right_cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00999126/gpt_generated.stl')
