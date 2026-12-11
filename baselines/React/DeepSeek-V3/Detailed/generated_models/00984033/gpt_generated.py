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
        width = 0.017559
        height = 0.546823
        hole_diameter = 0.301003
        hole_radius = hole_diameter / 2
    
        # Hole positions (from top-left corner)
        first_hole_x = 0.446488
        first_hole_y = 0.050167
        hole_spacing = hole_diameter + 0.050167
    
        # Create base plate
        plate = cq.Workplane("XY").box(length, width, height)
    
        # Create holes (positioned from top-left corner)
        hole_positions = [
            (first_hole_x, -first_hole_y),  # Convert to CAD coordinates (Y is inverted)
            (first_hole_x + hole_spacing, -first_hole_y),
            (first_hole_x + 2 * hole_spacing, -first_hole_y)
        ]
    
        # Add holes to plate
        plate = plate.faces(">Z").workplane() \
            .pushPoints(hole_positions) \
            .hole(hole_diameter)
    
        # Rotate 180 degrees around Z-axis
        plate = plate.rotate((0, 0, 0), (0, 0, 1), 180)
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00984033/gpt_generated.stl')
