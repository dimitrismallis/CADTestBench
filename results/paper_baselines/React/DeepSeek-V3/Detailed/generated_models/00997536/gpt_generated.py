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
        # Create the main cylinder
        cylinder_diameter = 0.988192
        cylinder_height = 0.75
    
        # Create octagonal hole
        octagon_diameter = 0.79436
        octagon_radius = octagon_diameter / 2
        num_sides = 8  # For regular octagon
    
        # Create the cylinder first
        result = (
            cq.Workplane("XY")
            .circle(cylinder_diameter / 2)
            .extrude(cylinder_height)
        )
    
        # Add octagonal hole through the cylinder
        result = (
            result.faces(">Z")
            .workplane()
            .polygon(num_sides, octagon_diameter, circumscribed=True)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997536/gpt_generated.stl')
