import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Rhombus parameters
        length = 0.375   # longer diagonal (along X axis)
        width = 0.11438  # shorter diagonal (along Y axis)
        height = 0.75    # extrusion height
    
        # Half-diagonals
        half_length = length / 2  # 0.1875
        half_width = width / 2    # 0.05719
    
        # Rhombus vertices (diamond shape):
        # Top, Right, Bottom, Left
        top    = (0, half_width)
        right  = (half_length, 0)
        bottom = (0, -half_width)
        left   = (-half_length, 0)
    
        # Create the rhombus profile using lineTo and close
        result = (
            cq.Workplane("XY")
            .moveTo(top[0], top[1])
            .lineTo(right[0], right[1])
            .lineTo(bottom[0], bottom[1])
            .lineTo(left[0], left[1])
            .close()
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00038438/gpt_generated.stl')
