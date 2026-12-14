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
        # --- Parameters ---
        desk_length = 120.0   # X direction
        desk_width = 60.0     # Y direction
        desk_thickness = 6.0  # Z direction
        corner_cut = 15.0     # Size of right triangle cut from each corner
    
        leg_hex_diameter = 40.0  # Flat-to-flat distance of hex leg
        leg_height = 60.0        # Height of each leg
    
        # --- Desk Surface: Octagonal Sketch ---
        # Define the 8 points of the octagon (rectangle with right triangles cut from corners)
        hw = desk_width / 2
        hl = desk_length / 2
        cc = corner_cut
    
        pts = [
            ( hl - cc,  hw),  # Top right, after cut
            (-(hl - cc),  hw),  # Top left, after cut
            (-hl,  hw - cc),  # Left top, after cut
            (-hl, -(hw - cc)),  # Left bottom, after cut
            (-(hl - cc), -hw),  # Bottom left, after cut
            ( hl - cc, -hw),  # Bottom right, after cut
            ( hl, -(hw - cc)),  # Right bottom, after cut
            ( hl,  hw - cc),  # Right top, after cut
        ]
    
        desk_surface = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(desk_thickness)
        )
    
        # --- Hexagonal Legs ---
        # Place hexagons at each end (centered on Y axis, at X = +/- (desk_length/2 - leg_hex_diameter/2))
        # Flat-to-flat distance is leg_hex_diameter, so circumscribed radius:
        hex_radius = leg_hex_diameter / 2 / math.cos(math.pi/6)
    
        # Position for each leg (centered on Y, at each end in X)
        leg_offset_x = (desk_length / 2) - (leg_hex_diameter / 2)
        leg_z = -leg_height  # Legs go downward from bottom of desk
    
        # First leg (right end)
        leg1 = (
            cq.Workplane("XY")
            .center(leg_offset_x, 0)
            .polygon(6, leg_hex_diameter)
            .extrude(leg_z)
        )
    
        # Second leg (left end)
        leg2 = (
            cq.Workplane("XY")
            .center(-leg_offset_x, 0)
            .polygon(6, leg_hex_diameter)
            .extrude(leg_z)
        )
    
        # Combine all parts
        result = desk_surface.union(leg1).union(leg2)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998698/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998698/gpt_generated.step')
