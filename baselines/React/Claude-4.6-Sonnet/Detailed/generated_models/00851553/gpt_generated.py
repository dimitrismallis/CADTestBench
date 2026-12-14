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
        # Dimensions
        top_length = 1.05974
        top_width = 0.362338
        top_height = 0.362338  # depth = width
    
        cutout_length = 0.954546
        cutout_width = 0.261039
        cutout_depth = 0.314632
    
        leg_length = 0.041039   # X dimension
        leg_width = 0.136796    # Y dimension
        leg_height = 0.314632   # Z dimension
    
        rod_diameter = 0.108522
        rod_radius = rod_diameter / 2.0
    
        # The top surface box, centered at origin in XY, sitting on Z=0 to Z=top_height
        # We'll place it so bottom is at Z=0, top at Z=top_height
        # centered=(True, True, False) means centered in X and Y, starts at Z=0
    
        top_box = (
            cq.Workplane("XY")
            .box(top_length, top_width, top_height, centered=(True, True, False))
        )
    
        # Cut out the hollow interior from the top
        # The cutout is centered in X and Y, and goes from the top down by cutout_depth
        # So cutout starts at Z = top_height - cutout_depth = 0.362338 - 0.314632 = 0.047706
        # and goes up to Z = top_height
        # We cut from the top face downward
        top_with_hollow = (
            top_box
            .faces(">Z").workplane()
            .rect(cutout_length, cutout_width)
            .cutBlind(cutout_depth)
        )
    
        # Now add legs
        # Legs are at left and right ends of the top box
        # Left leg: centered at X = -(top_length/2 - leg_length/2), Y=0
        # Right leg: centered at X = +(top_length/2 - leg_length/2), Y=0
        # Legs hang down from the bottom of the top box (Z=0), going to Z=-leg_height
    
        left_leg_x = -(top_length / 2 - leg_length / 2)
        right_leg_x = +(top_length / 2 - leg_length / 2)
    
        # Add left leg - box centered in X at left_leg_x, centered in Y at 0, from Z=-leg_height to Z=0
        workbench = (
            top_with_hollow
            .union(
                cq.Workplane("XY")
                .transformed(offset=cq.Vector(left_leg_x, 0, -leg_height))
                .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            )
            .union(
                cq.Workplane("XY")
                .transformed(offset=cq.Vector(right_leg_x, 0, -leg_height))
                .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            )
        )
    
        # Add connecting rod between the legs
        # The rod connects the inner faces of the two legs
        # Inner face of left leg: X = left_leg_x + leg_length/2
        # Inner face of right leg: X = right_leg_x - leg_length/2
        # Rod length = distance between inner faces
        rod_length = right_leg_x - leg_length/2 - (left_leg_x + leg_length/2)
        rod_center_x = 0  # centered between legs
    
        # Rod positioned near bottom of legs
        # Legs go from Z=-leg_height to Z=0
        # Place rod center at Z = -leg_height + rod_radius (near bottom)
        rod_center_z = -leg_height + rod_radius + 0.01  # slightly above bottom
    
        # Rod is a cylinder along X axis
        # Create cylinder along X axis: use YZ plane, revolve or use cylinder with direction
        rod = (
            cq.Workplane("YZ")
            .transformed(offset=cq.Vector(0, rod_center_z, rod_center_x))
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        # Actually, let's create the rod properly along X axis
        # Cylinder along X: workplane YZ, extrude in both directions
        rod = (
            cq.Workplane("YZ", origin=(0, 0, rod_center_z))
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        # Mirror to get both halves
        rod_full = rod.union(
            cq.Workplane("YZ", origin=(0, 0, rod_center_z))
            .circle(rod_radius)
            .extrude(rod_length / 2)
            .mirror("YZ")
        )
    
        # Simpler approach: create cylinder along X axis directly
        rod_full = (
            cq.Workplane("YZ")
            .workplane(offset=0)
            .transformed(offset=cq.Vector(0, rod_center_z, 0))
            .circle(rod_radius)
            .extrude(rod_length)
            .translate((-rod_length/2, 0, 0))
        )
    
        workbench = workbench.union(rod_full)
    
        return workbench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00851553/gpt_generated.stl')
