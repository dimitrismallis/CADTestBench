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
        total_length = 120.0   # total length of the brace
        width = 30.0           # width (diameter of semi-circles)
        thickness = 4.0        # plate thickness
        hole_diameter = 8.0    # hole diameter
    
        # The slot2D creates a stadium shape: a rectangle with semi-circular ends
        # slot2D(length, diameter) where length is the straight section length
        # Total length = straight_length + diameter
        straight_length = total_length - width  # = 90mm straight section
    
        # Create the stadium-shaped plate
        result = (
            cq.Workplane("XY")
            .slot2D(straight_length, width, angle=0)
            .extrude(thickness)
        )
    
        # Add holes near each semi-circular end
        # The slot2D is centered at origin, so ends are at ±(straight_length/2) in X
        # Hole centers at ±(straight_length/2) in X (at the center of each semi-circle)
        hole_offset = straight_length / 2.0  # = 45mm from center
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([(-hole_offset, 0), (hole_offset, 0)])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00032961/gpt_generated.stl')
