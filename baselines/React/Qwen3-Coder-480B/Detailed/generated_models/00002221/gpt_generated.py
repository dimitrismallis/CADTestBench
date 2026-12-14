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
        short_dim = 0.0625  # thickness of each piece
        long_dim = 0.75     # length of the connecting edge
        thin_dim = 0.0034   # height/thickness of each piece
    
        # Create first rectangle (like a floor piece)
        # Dimensions: long_dim (X) × short_dim (Y) × thin_dim (Z)
        # Centered at origin
        rect1 = cq.Workplane("XY").box(long_dim, short_dim, thin_dim)
    
        # Create second rectangle (like a wall piece) perpendicular to first
        # Dimensions: long_dim (X) × thin_dim (Y) × short_dim (Z)
        # Positioned so it connects along the long edge
        # It should connect along the same X-axis span as rect1, but extend in the Z direction
        rect2 = cq.Workplane("XZ").box(long_dim, thin_dim, short_dim).translate((0, 0, short_dim/2))
    
        # Combine both rectangles
        result = rect1.union(rect2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00002221/gpt_generated.stl')
