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
        # Parameters
        bottom_length = 0.628103
        top_length = 0.240157
        height = 0.722001
        angle_deg = 70
        top_shift = 0.009237
        extrude_height = 0.011084
        final_shift = -0.018474  # negative for left shift
    
        # Calculate trapezoid geometry
        angle_rad = math.radians(angle_deg)
        bottom_half = bottom_length / 2
        top_half = top_length / 2
    
        # Calculate side offset (difference between bottom and top)
        side_offset = height / math.tan(angle_rad)
    
        # Calculate all four vertices in order (clockwise or counter-clockwise)
        vertices = [
            (-bottom_half, 0),  # bottom left
            (bottom_half, 0),   # bottom right
            (top_half - side_offset + top_shift, height),  # top right
            (-top_half - side_offset + top_shift, height)  # top left
        ]
    
        # Create sketch using polygon
        s = cq.Sketch().polygon(vertices)
    
        # Create 3D plate
        plate = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(extrude_height)
            .translate((final_shift, 0, 0))
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00999141/gpt_generated.stl')
