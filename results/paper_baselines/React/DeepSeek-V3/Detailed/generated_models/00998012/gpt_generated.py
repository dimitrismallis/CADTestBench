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
        base_length = 0.9375
        base_width = 1.5
        base_height = 0.375
    
        # L-shape dimensions
        l_vert_length = 0.234375
        l_vert_height = 0.328125
        l_horiz_length = base_length
        l_extrude_height = l_vert_height  # Extrusion matches vertical part height
    
        # Create base block
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create L-shaped sketch on top of base
        l_shape = (
            cq.Workplane("XY")
            .workplane(offset=base_height)  # Move to top of base
            .moveTo(-base_length/2, base_width/2)  # Start at top-right corner
            .hLineTo(-base_length/2 + l_vert_length)  # Vertical part of L
            .vLineTo(base_width/2 - l_vert_height)  # Down to start horizontal
            .hLineTo(base_length/2)  # Horizontal part of L
            .vLineTo(base_width/2)  # Back up to complete L
            .close()  # Close the wire
            .extrude(l_extrude_height)  # Extrude L-shape upwards
        )
    
        # Combine base and L-shape
        result = base.union(l_shape)
    
        # Center the entire structure vertically
        result = result.translate((0, 0, -base_height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998012/gpt_generated.stl')
