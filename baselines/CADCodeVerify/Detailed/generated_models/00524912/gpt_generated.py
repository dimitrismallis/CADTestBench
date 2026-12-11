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
        # Dimensions for the larger rectangle (door)
        door_length = 0.416808
        door_width = 0.033235
        door_height = 0.75
    
        # Dimensions for the smaller rectangle (hinge)
        hinge_length = 0.211685
        hinge_width = 0.065736
        hinge_height = 0.411987
    
        # Padding from the base of the door
        padding = 0.0065309
    
        # Create the door (larger rectangle) on the XY plane, centered at origin
        door = cq.Workplane("XY").box(door_length, door_width, door_height, centered=True)
    
        # The hinge (smaller rectangle) is to be in the YZ plane, centered at the same point as the door,
        # rotated 90° about Z, and translated to connect at one edge with padding from the base.
    
        # The hinge's length should run along X, width along Y, height along Z after rotation.
        # After rotation, the hinge's length will be along Y, width along -X.
        # To connect at one edge, we need to translate it so that its -X face is flush with the +X face of the door,
        # and its bottom face is at padding above the bottom of the door.
    
        # Calculate translation:
        # X: Move so that the hinge's -X face is flush with the door's +X face:
        #   X = (door_length/2) + (hinge_width/2)
        # Y: Centered (0)
        # Z: Bottom of hinge at (-(door_height/2) + padding) + (hinge_height/2)
        hinge_x = (door_length / 2) + (hinge_width / 2)
        hinge_y = 0
        hinge_z = -(door_height / 2) + padding + (hinge_height / 2)
    
        # Create the hinge box centered at origin, then rotate and translate
        hinge = (
            cq.Workplane("XY")
            .box(hinge_length, hinge_width, hinge_height, centered=True)
            .rotate((0,0,0), (0,0,1), 90)  # rotate 90° about Z axis
            .translate((hinge_x, hinge_y, hinge_z))
        )
    
        # Combine door and hinge
        result = door.add(hinge)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00524912/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00524912/gpt_generated.step')
