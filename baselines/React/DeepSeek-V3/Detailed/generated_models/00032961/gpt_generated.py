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
        length = 1.49973
        width = 0.16071
        thickness = 0.05357
        hole_diameter = 0.080357
        radius = width/2
    
        # Create the rectangular center section
        rect_length = length - width  # Subtract the circle diameters
        center_section = (
            cq.Workplane("XY")
            .rect(rect_length, width)
            .extrude(thickness)
        )
    
        # Create the semi-circular end caps
        left_cap = (
            cq.Workplane("XY")
            .moveTo(-rect_length/2, 0)
            .circle(radius)
            .extrude(thickness)
        )
    
        right_cap = (
            cq.Workplane("XY")
            .moveTo(rect_length/2, 0)
            .circle(radius)
            .extrude(thickness)
        )
    
        # Combine all parts
        brace = center_section.union(left_cap).union(right_cap)
    
        # Add holes at each end
        hole_offset = length/2 - hole_diameter/2
        brace = (
            brace.faces(">Z").workplane()
            .pushPoints([(-hole_offset, 0), (hole_offset, 0)])
            .hole(hole_diameter)
        )
    
        return brace
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00032961/gpt_generated.stl')
