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
        cylinder_radius = 10      # radius of the main cylinder
        cylinder_height = 40      # height of the main cylinder
    
        cap_radius = 20           # radius of the larger circle (cap)
        cap_thickness = 5         # thickness of the cap extrusion
    
        # Position the cap near the top of the cylinder
        cap_z_position = cylinder_height - cap_thickness  # near the top
    
        # Step 1: Create the main cylinder (extruded circle)
        cylinder = (
            cq.Workplane("XY")
            .circle(cylinder_radius)
            .extrude(cylinder_height)
        )
    
        # Step 2: Create a larger circle near the top of the cylinder and extrude it
        cap = (
            cq.Workplane("XY")
            .workplane(offset=cap_z_position)
            .circle(cap_radius)
            .extrude(cap_thickness)
        )
    
        # Step 3: Union the two shapes together
        result = cylinder.union(cap)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00982481/gpt_generated.stl')
