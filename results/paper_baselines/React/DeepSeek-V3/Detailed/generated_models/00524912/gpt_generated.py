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
        # Door dimensions
        door_length = 0.416808
        door_width = 0.033235
        door_height = 0.75
    
        # Hinge dimensions
        hinge_length = 0.211685
        hinge_width = 0.065736
        hinge_height = 0.411987
    
        # Padding between door and hinge
        padding = 0.0065309
    
        # Create door in XY plane
        door = cq.Workplane("XY").box(door_length, door_width, door_height)
    
        # Calculate hinge position - aligned with door edge
        # Positioned at door's edge (X = door_length/2) with padding
        hinge_x_pos = door_length/2 + hinge_width/2
        hinge_z_pos = -door_height/2 + padding + hinge_height/2
    
        # Create hinge in YZ plane, rotated 90° around Z and positioned at door edge
        hinge = (
            cq.Workplane("YZ")
            .transformed(offset=(hinge_x_pos, 0, hinge_z_pos), rotate=(0, 0, 90))
            .box(hinge_length, hinge_width, hinge_height)
        )
    
        # Combine both parts
        combined = door.union(hinge)
    
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00524912/gpt_generated.stl')
