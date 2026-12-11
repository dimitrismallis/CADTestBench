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
        # Create U-shaped base with proper cutout
        u_shape = (
            cq.Workplane("XY")
            .rect(60, 40)        # Outer rectangle
            .extrude(10)         # First extrude to create 3D object
            .faces(">Z")         # Select top face
            .workplane()
            .rect(30, 20)        # Inner rectangle
            .cutBlind(-10)       # Cut downward to create U-shape
        )
    
        # Create left square with precise overlap
        left_square = (
            cq.Workplane("XY")
            .workplane(offset=0)
            .moveTo(-(30-1), -(20-1))  # 1mm overlap on each side
            .rect(10, 10)              # 10x10mm square
            .extrude(10)               # Match U-shape height
        )
    
        # Create right square with precise overlap
        right_square = (
            cq.Workplane("XY")
            .workplane(offset=0)
            .moveTo((30-1), -(20-1))   # 1mm overlap on each side
            .rect(10, 10)              # 10x10mm square
            .extrude(10)               # Match U-shape height
        )
    
        # Combine all parts
        final_result = u_shape.union(left_square).union(right_square)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00300037/gpt_generated.stl')
