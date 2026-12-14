import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 1.5
        width = 1.02857
        height = 0.17143
    
        hole_diameter = 0.095635
    
        # Inset distances
        inset_length = 0.263507   # inset from length edges (x direction)
        inset_width = 0.219429    # inset from width edges (y direction)
    
        # Hole positions (box is centered at origin)
        x_pos = length / 2 - inset_length    # 0.75 - 0.263507 = 0.486493
        y_pos = width / 2 - inset_width      # 0.514285 - 0.219429 = 0.294856
    
        # Four corner hole positions
        hole_positions = [
            ( x_pos,  y_pos),
            ( x_pos, -y_pos),
            (-x_pos,  y_pos),
            (-x_pos, -y_pos),
        ]
    
        # Create the rectangular prism
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .faces(">Z")
            .workplane()
            .pushPoints(hole_positions)
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00006578/gpt_generated.stl')
