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
        # Hexagon parameters
        side_length = 0.61859
        head_height = 0.214286
    
        # Screw shaft parameters
        shaft_diameter = 0.321427
        shaft_length = 0.75025
    
        # Calculate hexagon diameter (distance between opposite sides)
        hex_diameter = 2 * side_length / math.tan(math.pi/6)
    
        # Create hexagonal head
        screw = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)  # Use calculated diameter
            .extrude(head_height)
        )
    
        # Add cylindrical shaft centered on hexagon
        screw = (
            screw.faces(">Z")
            .workplane()
            .circle(shaft_diameter/2)
            .extrude(-shaft_length)
        )
    
        return screw
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00689964/gpt_generated.stl')
