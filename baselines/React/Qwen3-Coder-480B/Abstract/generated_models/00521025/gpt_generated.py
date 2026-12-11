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
        # Define base rectangle dimensions
        base_length = 80.0
        base_width = 40.0
        base_height = 5.0  # Slight extrusion
    
        # Calculate hole dimensions (1/8th of base)
        hole_length = base_length / 8.0
        hole_width = base_width / 8.0
    
        # Create base rectangle and extrude
        result = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Create hole near bottom, centered horizontally
        # Position hole workplane close to bottom edge
        # Using offset from bottom edge rather than centering in middle 1/8 region
        offset_from_bottom = hole_width/2 + 2  # Small margin from bottom
        hole_position_y = -base_width/2 + offset_from_bottom
    
        result = (result
                  .faces(">Z")  # Select top face
                  .workplane()
                  .center(0, hole_position_y)  # Center horizontally, close to bottom vertically
                  .rect(hole_length, hole_width)
                  .cutThruAll())
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521025/gpt_generated.stl')
