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
        # Define pentagon vertices (irregular, bottom edge shortest)
        # Coordinates chosen so bottom edge (p0-p1) is shortest
        p0 = (0, 0)      # bottom left
        p1 = (8, 0)      # bottom right (shortest edge: 8 units)
        p2 = (12, 10)    # right
        p3 = (4, 18)     # top
        p4 = (-3, 11)    # left
    
        # Height of pentagon (approx): from y=0 to y=18 => 18 units
        pent_height = 18
        extrude_height = pent_height * 1.9  # almost twice the pentagon height
    
        # Create the irregular pentagon sketch
        s = (
            cq.Sketch()
            .segment(p0, p1)
            .segment(p1, p2)
            .segment(p2, p3)
            .segment(p3, p4)
            .segment(p4, p0)
            .assemble()
        )
    
        # Place sketch on XY and extrude
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(extrude_height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998398/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998398/gpt_generated.step')
