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
        diameter = 0.375
        height = 0.691189
        top_cut_length = 0.208765
    
        # Create the base cylinder
        cylinder = cq.Workplane("XY").cylinder(height, diameter/2)
    
        # Create precise cutting wedge
        # The wedge will remove exactly 120 degrees (1/3) of the cylinder
        wedge = (
            cq.Workplane("XZ")
            .moveTo(0, 0)  # Start at base center
            .lineTo(diameter/2 * math.cos(math.radians(60)), 0)  # 60 degrees from center
            .lineTo(top_cut_length, height)  # Specified top point
            .lineTo(0, height)  # Back to center top
            .close()
            .extrude(diameter)  # Make wedge thick enough
            .rotate((0,0,0), (0,1,0), 90)  # Rotate to proper cutting orientation
        )
    
        # Cut the cylinder with the wedge
        sliced_cylinder = cylinder.cut(wedge)
    
        # Rotate for better viewing orientation
        final_result = sliced_cylinder.rotate((0,0,0), (1,0,0), 90)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00036518/gpt_generated.stl')
