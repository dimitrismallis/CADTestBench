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
        length = 1.5
        width = 0.016304
        height = 1.22283
        hole_diameter = 0.130435
        hole_spacing = 0.195652
        first_hole_offset = 0.433378
    
        # Create base rectangle
        result = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions (x coordinates)
        hole_positions = [
            (first_hole_offset, 0),
            (first_hole_offset + hole_spacing, 0),
            (first_hole_offset + 2 * hole_spacing, 0)
        ]
    
        # Add through-holes (centered through width and height)
        result = (
            result.faces(">Y").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_positions)
            .hole(hole_diameter, height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997373/gpt_generated.stl')
