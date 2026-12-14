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
        # Dimensions from prompt
        L = 0.75   # base length (X)
        W = 0.30   # base width  (Y)
    
        base_h = 0.15
        total_h = 0.45
        extra_h = total_h - base_h
    
        # Assumptions to define the U-channel (prompt doesn't specify wall thickness/opening)
        wall = 0.06
        # U opening is on +Y side; pocket depth from +Y edge inward
        opening_depth = 0.22
    
        # Closing rectangle: wider than U width by 0.45 (along Y)
        close_W = W + 0.45
        # Close only the mouth region (short length along X)
        close_len_x = 0.20
    
        # --- Base solid block (footprint given) ---
        base = cq.Workplane("XY").box(L, W, base_h, centered=(True, True, False))
    
        # --- Cut U-shaped channel through the base thickness ---
        # Create a pocket that removes the interior, leaving side/bottom walls -> U shape.
        inner_L = L - 2 * wall
        inner_W = W - 2 * wall
    
        # Position the pocket so that it opens to +Y edge:
        # Pocket extends from +Y edge inward by opening_depth, but also removes most of the interior.
        # We'll cut a rectangle that reaches the +Y edge, leaving a bottom wall (in -Y) and two side walls.
        pocket_depth_y = W - wall  # nearly full width, leaving bottom wall thickness=wall at -Y
        pocket_center_y = (W / 2) - (pocket_depth_y / 2)  # flush with +Y edge
    
        u_cut = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, pocket_center_y)
            .rect(inner_L, pocket_depth_y)
            .cutBlind(-base_h)  # cut through the 0.15 base
        )
    
        # Also remove an additional "mouth relief" band to ensure the opening is clearly U-shaped
        # (this makes the mouth a bit wider/open and avoids leaving a thin top rim)
        mouth_band = (
            cq.Workplane("XY")
            .center(0, (W/2) - (opening_depth/2))
            .rect(L + 1.0, opening_depth)
            .extrude(base_h)
        )
        u_cut = u_cut.cut(mouth_band)
    
        # --- Closing rectangle/cap at the mouth (wider by 0.45 in Y), located at +Y side, short in X ---
        # Place cap so it "closes" the open part near +Y edge.
        cap_center_y = (W / 2) - (wall / 2)
    
        cap_base = (
            cq.Workplane("XY")
            .center(0, cap_center_y)
            .rect(close_len_x, close_W)
            .extrude(base_h)
        )
    
        result = u_cut.union(cap_base)
    
        # Extend the cap upward to total height (adds extra_h above the base thickness)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cap_center_y)
            .rect(close_len_x, close_W)
            .extrude(extra_h, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034256/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034256/gpt_generated.step')
