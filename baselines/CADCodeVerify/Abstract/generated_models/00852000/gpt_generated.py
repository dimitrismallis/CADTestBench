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
        square_size = 20
        square_thickness = 4
        shell_thickness = 1.5
    
        center_circle_d = 7
        center_circle_h = 3.2  # slightly less than square_thickness
    
        corner_circle_d = 5
        corner_circle_h = 2.5  # slightly less than square_thickness
    
        # Offset from center to place corner circles (inset from corner)
        inset = 3
    
        # 1. Create square and extrude
        base = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(square_thickness)
        )
    
        # 2. Hollow out inside, leave top closed
        hollowed = base.faces(">Z").shell(-shell_thickness)
    
        # 3. Centered bottom circle, extruded up
        center_circle = (
            cq.Workplane("XY")
            .circle(center_circle_d / 2)
            .extrude(center_circle_h)
        )
    
        # 4. Four corner circles on top, extruded up
        # Calculate positions: (±offset, ±offset)
        offset = (square_size / 2) - inset
        corner_positions = [
            ( offset,  offset),
            (-offset,  offset),
            (-offset, -offset),
            ( offset, -offset),
        ]
        corner_circles = (
            cq.Workplane("XY", origin=(0,0,square_thickness))
            .pushPoints(corner_positions)
            .circle(corner_circle_d / 2)
            .extrude(corner_circle_h)
        )
    
        # Combine all parts
        result = hollowed.union(center_circle).union(corner_circles)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00852000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00852000/gpt_generated.step')
