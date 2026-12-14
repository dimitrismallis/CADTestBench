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
        # Dimensions
        length = 1.16102
        width = 0.0729
        height = 1.5
        hole_diameter = 0.072899
        hole_radius = hole_diameter / 2
    
        # Create the rectangular plate
        # length along X, width along Y, height along Z
        plate = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions
        # Left hole: 0.252909 from left edge (left edge at x = -length/2)
        left_hole_x = -length / 2 + 0.252909  # = -0.580510 + 0.252909 = -0.327601
    
        # Right hole: 0.127776 from right edge (right edge at x = length/2)
        right_hole_x = length / 2 - 0.127776  # = 0.580510 - 0.127776 = 0.452734
    
        # Both holes: 0.595655 from top (top at z = height/2)
        hole_z = height / 2 - 0.595655  # = 0.75 - 0.595655 = 0.154345
    
        # Holes go through the Y direction (through the width)
        # Use the face on the +Y side to drill holes through
        result = (
            plate
            .faces(">Y")
            .workplane()
            .pushPoints([(left_hole_x, hole_z), (right_hole_x, hole_z)])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00033093/gpt_generated.stl')
