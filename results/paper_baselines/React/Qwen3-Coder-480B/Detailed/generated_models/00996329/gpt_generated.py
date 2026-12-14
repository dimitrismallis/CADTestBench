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
        width = 0.333333  # Width of the vertical flange
        height = 0.083333  # Thickness of the bracket
        length = 0.75 - height  # 0.666667 - Length of the horizontal base
    
        # Create L-shaped bracket by defining the 2D profile and extruding
        bracket = (
            cq.Workplane("XY")
            # Draw the L shape as a polygon
            .moveTo(0, 0)
            .lineTo(length, 0)
            .lineTo(length, height)
            .lineTo(height, height)
            .lineTo(height, width)
            .lineTo(0, width)
            .close()
            .extrude(height)
        )
    
        return bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00996329/gpt_generated.stl')
