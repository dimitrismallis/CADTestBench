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
        rect_length = 50.0
        rect_width = 30.0
        cutout_size = 5.0
    
        # Create the base rectangle and extrude
        result = cq.Workplane("XY").rect(rect_length, rect_width).extrude(10)
    
        # Create workplane on top face for adding cutouts
        result = result.faces(">Z").workplane()
    
        # Define corner points for cutouts
        half_length = rect_length / 2
        half_width = rect_width / 2
        offset = cutout_size / 2
    
        corner_points = [
            (half_length - offset, half_width - offset),    # Top-right
            (half_length - offset, -half_width + offset),   # Bottom-right
            (-half_length + offset, half_width - offset),   # Top-left
            (-half_length + offset, -half_width + offset)   # Bottom-left
        ]
    
        # Push points to corner locations and create square cutouts
        result = result.pushPoints(corner_points).rect(cutout_size, cutout_size).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670274/gpt_generated.stl')
