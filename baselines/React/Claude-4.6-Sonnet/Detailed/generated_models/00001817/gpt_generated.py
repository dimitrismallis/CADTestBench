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
        # Table top dimensions
        top_length = 1.20302
        top_width = 0.55872
        top_height = 0.020134
    
        # Leg dimensions
        leg_size = 0.060403
        leg_height = 0.75
    
        # Create the table top centered at origin on XY plane
        # Table top spans Z from -top_height/2 to +top_height/2
        table_top = cq.Workplane("XY").box(top_length, top_width, top_height)
    
        # Leg corner positions (inset from edges by half leg size)
        half_leg = leg_size / 2.0
        corner_x = top_length / 2.0 - half_leg
        corner_y = top_width / 2.0 - half_leg
    
        # Bottom of table top is at Z = -top_height/2
        # Legs hang below: leg center Z = -top_height/2 - leg_height/2
        z_bottom = -top_height / 2.0
        leg_z_center = z_bottom - leg_height / 2.0
    
        corners = [
            ( corner_x,  corner_y),
            ( corner_x, -corner_y),
            (-corner_x,  corner_y),
            (-corner_x, -corner_y),
        ]
    
        result = table_top
    
        for (cx, cy) in corners:
            leg = (
                cq.Workplane(cq.Plane(origin=(cx, cy, leg_z_center), normal=(0, 0, 1)))
                .box(leg_size, leg_size, leg_height)
            )
            result = result.union(leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00001817/gpt_generated.stl')
