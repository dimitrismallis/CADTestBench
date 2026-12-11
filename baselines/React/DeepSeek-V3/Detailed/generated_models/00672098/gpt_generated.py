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
        length = 0.337772
        width = 0.75
        height = 0.021792
    
        # Margin dimensions
        margin = 0.01816
    
        # Calculate inner rectangle dimensions
        inner_length = length - 2 * margin
        inner_width = width - margin  # Only subtract from top (to create U shape)
    
        # Create base rectangle
        base = cq.Workplane("XY").box(length, width, height)
    
        # Create U-shape by cutting inner rectangle
        u_shape = (
            base.faces(">Z").workplane()
            .rect(inner_length, inner_width)
            .cutBlind(-height)  # Cut downward through the base
        )
    
        # Extrude the entire U-shaped solid by a small amount
        final_result = u_shape.faces(">Z").extrude(0.01)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672098/gpt_generated.stl')
