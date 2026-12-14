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
        # --- Given dimensions (units as provided) ---
        L = 0.75         # overall X length
        W = 0.199115     # overall Y width
        H = 0.165929     # extrusion height
    
        # Corner pad dims (given as "squares" but rectangular values)
        pad_x = 0.126106
        pad_y = 0.225664
    
        # --- U-shape construction choices (not specified explicitly) ---
        t = 0.05         # wall thickness
        leg_depth = 0.14 # leg height from bottom
    
        # Clamp for safety
        t = min(t, L / 4.0, W / 3.0)
        leg_depth = max(min(leg_depth, W), t)
    
        overlap = 0.01
    
        # Outer rectangle corners at x=±L/2, y=±W/2
        xL, xR = -L / 2.0, L / 2.0
        yB, yT = -W / 2.0, W / 2.0
    
        # Build a literal U-shaped *solid* as union of 3 rectangles in a Sketch, then extrude
        u_sk = (
            cq.Sketch()
            # bottom bar
            .rect(L, t).moved(cq.Location(cq.Vector(0, yB + t/2.0, 0)))
            # left leg
            .rect(t, leg_depth).moved(cq.Location(cq.Vector(xL + t/2.0, yB + leg_depth/2.0, 0)))
            # right leg
            .rect(t, leg_depth).moved(cq.Location(cq.Vector(xR - t/2.0, yB + leg_depth/2.0, 0)))
        )
    
        u_solid = cq.Workplane("XY").placeSketch(u_sk).extrude(H)
    
        # Pads at bottom-left and bottom-right corners, slightly overlapping into the U
        left_pad_center = (xL + pad_x/2.0 - overlap, yB + pad_y/2.0 - overlap)
        right_pad_center = (xR - pad_x/2.0 + overlap, yB + pad_y/2.0 - overlap)
    
        pads = (
            cq.Workplane("XY")
            .pushPoints([left_pad_center, right_pad_center])
            .rect(pad_x, pad_y)
            .extrude(H)
        )
    
        final_result = u_solid.union(pads)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00300037/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00300037/gpt_generated.step')
