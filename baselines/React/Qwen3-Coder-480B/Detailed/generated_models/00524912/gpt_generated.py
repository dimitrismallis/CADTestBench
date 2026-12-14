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
        large_length = 0.416808  # X dimension of door
        large_width = 0.033235   # Y dimension of door
        large_height = 0.75      # Z dimension of door (extrusion)
    
        small_length = 0.211685  # Y dimension of hinge
        small_width = 0.065736   # Z dimension of hinge
        small_height = 0.411987  # X dimension of hinge (extrusion thickness)
        padding = 0.0065309
    
        # Create the larger rectangle (door) in XY plane
        door = cq.Workplane("XY").box(large_length, large_width, large_height)
    
        # Create the smaller rectangle (hinge) in YZ plane
        # Position it to connect at one edge of the door with padding from base
        # Door spans from -large_height/2 to +large_height/2 in Z direction
        # Hinge should be at the left edge of door (in X direction) with padding from bottom
        hinge_x_pos = -large_length/2 + small_height/2  # At the left edge of door
        hinge_z_pos = -large_height/2 + padding + small_width/2  # Padding from base
    
        hinge = (
            cq.Workplane("YZ")
            .box(small_height, small_length, small_width)
            .translate((hinge_x_pos, 0, hinge_z_pos))
        )
    
        # Combine both parts
        result = door.union(hinge)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00524912/gpt_generated.stl')
