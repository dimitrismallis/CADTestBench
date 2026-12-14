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
        # Define dimensions
        width = 0.333333
        height = 0.083333
        length = 0.666667
    
        # Create proper L-shaped profile using line segments
        bracket = (
            cq.Workplane("XY")
            # Start at bottom left corner
            .moveTo(0, 0)
            # Draw vertical leg up
            .vLine(length)
            # Draw top horizontal leg right
            .hLine(width)
            # Draw down to create the step
            .vLine(-(length - width))
            # Draw left to complete the L
            .hLine(-width)
            # Close the wire
            .close()
            # Extrude to create 3D bracket
            .extrude(height)
        )
    
        return bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00996329/gpt_generated.stl')
