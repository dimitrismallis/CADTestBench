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
        cylinder_dia = 0.02262
        cylinder_height = 0.75
        hole_dia = 0.015476
    
        # Create main cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_dia/2)
    
        # Hole positions from edges (converted to absolute Z positions)
        top_hole_z = cylinder_height - 0.004167
        bottom_hole1_z = 0.123228
        bottom_hole2_z = 0.06399
    
        # Create holes at specific Z positions
        result = (
            cylinder
            # Top hole
            .faces(">Z").workplane(offset=-(cylinder_height - top_hole_z))
            .hole(hole_dia)
            # First bottom hole
            .faces(">Z").workplane(offset=-bottom_hole1_z)
            .hole(hole_dia)
            # Second bottom hole
            .faces(">Z").workplane(offset=-bottom_hole2_z)
            .hole(hole_dia)
        )
    
        # Rotate and translate for final orientation
        result = result.rotate((0,0,0), (1,0,0), 90).translate((0, 0, cylinder_height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521230/gpt_generated.stl')
