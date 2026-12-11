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
        # === Parameters ===
        # Top surface
        top_length = 90.0   # X direction
        top_width  = 30.0   # Y direction
        top_depth  = 30.0   # Z direction (= width)
        wall_thick = 3.0    # shell wall thickness
    
        # Legs
        leg_w = 8.0         # leg cross-section width (X)
        leg_d = 8.0         # leg cross-section depth (Y)
        leg_h = 24.0        # leg height (Z, downward) ≈ 3× leg_w
    
        # Rod
        rod_dia = 7.0       # slightly less than leg_w=8
    
        # === Top Surface (hollow box) ===
        # Place top surface with bottom at Z=0, centered in X and Y
        top = (
            cq.Workplane("XY")
            .box(top_length, top_width, top_depth, centered=(True, True, False))
            .faces(">Z")
            .shell(-wall_thick)
        )
    
        # === Legs ===
        # Left leg: centered at x = -(top_length/2 - leg_w/2), y=0
        # Right leg: centered at x = +(top_length/2 - leg_w/2), y=0
        # Legs extend downward from Z=0 to Z=-leg_h
        leg_x_offset = top_length / 2 - leg_w / 2  # 45 - 4 = 41
    
        left_leg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(-leg_x_offset, 0, -leg_h))
            .box(leg_w, leg_d, leg_h, centered=(True, True, False))
        )
    
        right_leg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(leg_x_offset, 0, -leg_h))
            .box(leg_w, leg_d, leg_h, centered=(True, True, False))
        )
    
        # === Connecting Rod ===
        # Rod runs along X axis at the bottom of the legs
        # Bottom of legs at Z = -leg_h, center of rod at Z = -leg_h + rod_dia/2
        rod_z = -leg_h + rod_dia / 2
        rod_length = 2 * leg_x_offset - leg_w  # distance between inner faces of legs
    
        # Actually, let's span from center of left leg to center of right leg
        rod_length_full = 2 * leg_x_offset  # from -41 to +41 = 82
    
        rod = (
            cq.Workplane("YZ")
            .transformed(offset=cq.Vector(0, rod_z, 0))
            .circle(rod_dia / 2)
            .extrude(rod_length_full, both=True)
        )
    
        # === Combine all parts ===
        result = top.union(left_leg).union(right_leg).union(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00851553/gpt_generated.stl')
