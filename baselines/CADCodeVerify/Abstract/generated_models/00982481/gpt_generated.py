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
        cyl_radius = 10
        cyl_height = 30
        cap_radius = 15
        cap_thickness = 5
        cap_offset = 2  # Distance below the top of the cylinder to place the cap
    
        # Create the base cylinder
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Place a workplane near the top of the cylinder, offset downward
        cap_wp = result.faces(">Z").workplane(offset=-cap_offset)
    
        # Draw a larger circle and extrude it upward to form the cap/collar
        result = (
            result
            .faces(">Z").workplane(offset=-cap_offset)
            .circle(cap_radius)
            .extrude(cap_thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00982481/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00982481/gpt_generated.step')
