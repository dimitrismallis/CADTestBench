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
        # Create base rectangular block
        base_length = 50
        base_width = 30
        base_height = 10
    
        # L-shape dimensions
        l_leg_length = 10
        l_leg_width = 10
        l_height = 5
    
        # Start with base rectangle and extrude
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Create L-shaped structure on top face
        # Work on the top face of the base
        top_wp = base.faces(">Z").workplane()
    
        # Create L-shape in top-right corner
        # Method 1: Create two rectangles and combine them
        # Horizontal part of L
        horizontal_rect = cq.Workplane("XY", origin=(base_length/2 - l_leg_length/2, base_width/2 - l_leg_width/2, base_height)).rect(l_leg_length, l_leg_width)
        # Vertical part of L  
        vertical_rect = cq.Workplane("XY", origin=(base_length/2 - l_leg_width/2, base_width/2 - l_leg_length/2, base_height)).rect(l_leg_width, l_leg_length)
    
        # Combine rectangles to form L-shape, then extrude
        l_shape = horizontal_rect.add(vertical_rect)
        result = base.union(l_shape.extrude(l_height))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998012/gpt_generated.stl')
