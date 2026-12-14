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
        # Define dimensions
        base_width = 0.440093
        base_height = 0.143395
        base_depth = 0.143395
    
        wall_inner_width = 0.382387
        wall_inner_length = 0.721321
        wall_height = 0.131228
        fillet_radius = 0.017381
    
        # Create base
        base = (
            cq.Workplane("XY")
            .rect(base_width, base_height)
            .extrude(base_depth)
        )
    
        # Create walls as separate solid
        walls = (
            cq.Workplane("XY")
            .workplane(offset=base_depth)
            .rect(base_width, base_height)  # outer rectangle
            .rect(wall_inner_width, wall_inner_length)  # inner rectangle
            .extrude(wall_height)
        )
    
        # Combine base and walls
        box = base.union(walls)
    
        # Fillet the inner edges of the walls
        box = (
            box.faces(">Z")
            .edges("<Z")
            .fillet(fillet_radius)
        )
    
        # Position the box
        final_x = base_width/2 - 0.030417
        final_y = base_height/2 - 0.030417 + 0.001564
        final_z = (base_depth + wall_height)/2
    
        return box.translate((final_x, final_y, final_z))
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998749/gpt_generated.stl')
