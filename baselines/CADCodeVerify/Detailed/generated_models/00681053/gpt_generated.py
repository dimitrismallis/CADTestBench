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
        length = 0.46077    # along X (spine)
        width = 0.75        # along Y (page width)
        height = 0.048077   # along Z (page thickness)
        open_angle_deg = 120  # angle between the two pages (obtuse)
        half_angle_rad = math.radians((open_angle_deg - 180) / 2)  # negative, for rotation
    
        # Left page: centered at origin, lying flat on XY
        left_page = (
            cq.Workplane("XY")
            .box(length, width, height, centered=(False, True, False))
        )
    
        # Right page: create at origin, then rotate and translate so its spine edge matches left page
        # The spine is along X=0, from Y=-width/2 to Y=width/2, Z=0
        # Rotate about Y axis at X=0 by +theta, then translate so the bottom face is at Z=0
        # The rotation axis is the spine edge: X=0, Y varies, Z=0
    
        # Create right page at origin, then move its spine to X=0, rotate, and translate
        right_page = (
            cq.Workplane("XY")
            .box(length, width, height, centered=(False, True, False))
            # Move so spine is at X=0
            .translate((0, 0, 0))
            # Rotate about Y axis at X=0 by -theta (open angle/2)
            .rotate((0,0,0), (0,1,0), -(open_angle_deg - 180)/2)
        )
    
        # Combine the two pages
        book = left_page.union(right_page)
    
        return book
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681053/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681053/gpt_generated.step')
