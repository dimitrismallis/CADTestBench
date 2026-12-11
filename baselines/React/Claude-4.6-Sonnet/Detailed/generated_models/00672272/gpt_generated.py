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
        # Main rectangle dimensions
        length = 0.647727
        width = 0.051136
        height = 0.025568
    
        # Small square dimensions
        small_length = 0.040483  # ~1/16 of rectangle length (0.647727/16 ≈ 0.040483)
        small_width = 0.051136   # same as main width
        small_height = 0.008523  # ~1/3 of main height (0.025568/3 ≈ 0.008523)
    
        # Create main rectangular box centered at origin
        main_box = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # The short ends are at x = ±length/2 = ±0.323864
        # Small rectangles are centered on these short edges
        # Their outer face aligns with the end of the main rectangle
        # Center of small rect x = ±(length/2 - small_length/2)
    
        x_offset = length / 2 - small_length / 2  # 0.323864 - 0.020242 = 0.303622
        z_bottom = height / 2  # top face of main box
        z_center = z_bottom + small_height / 2
    
        # Create small rectangle on positive X end
        small_box_pos = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(x_offset, 0, z_center))
            .box(small_length, small_width, small_height, centered=True)
        )
    
        # Create small rectangle on negative X end
        small_box_neg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(-x_offset, 0, z_center))
            .box(small_length, small_width, small_height, centered=True)
        )
    
        # Combine all parts
        result = main_box.union(small_box_pos).union(small_box_neg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672272/gpt_generated.stl')
