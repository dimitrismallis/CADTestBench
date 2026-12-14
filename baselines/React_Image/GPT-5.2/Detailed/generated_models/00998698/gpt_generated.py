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
        # --- Given rectangle dimensions (used as plate width/depth) ---
        rect_w = 0.5
        rect_d = 0.433013
    
        # Choose a plate length sufficient to host two Ø0.5 hexes with some margin
        plate_len = 1.5
    
        top_thk = 0.125
    
        # Corner cut size to make an octagon from the rectangle outline
        corner_cut = 0.0625
    
        # Hex legs
        hex_diam = 0.5
        hex_radius = hex_diam / 2.0
        leg_h = 0.75
    
        # Validate corner cut relative to plate cross-section (rect_w x rect_d)
        corner_cut = min(corner_cut, rect_w / 2.0 - 1e-6, rect_d / 2.0 - 1e-6)
    
        # Build an octagon in the Y direction (width) and X direction (length)
        hx = plate_len / 2.0
        hy = rect_w / 2.0
        c = corner_cut
    
        # Octagon points for a rectangle (plate_len x rect_w) with chamfered corners
        pts = [
            ( hx - c,  hy),
            (-hx + c,  hy),
            (-hx,      hy - c),
            (-hx,     -hy + c),
            (-hx + c, -hy),
            ( hx - c, -hy),
            ( hx,     -hy + c),
            ( hx,      hy - c),
        ]
    
        top = (
            cq.Workplane("XY")
            .polyline(pts).close()
            .extrude(top_thk)
        )
    
        # Place hexes at opposite ends along X, centered in Y
        # Keep a small inset so the hex doesn't overhang the plate.
        end_inset = 0.01
        x_off = (plate_len / 2.0) - hex_radius - end_inset
    
        result = (
            top.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
            .polygon(6, hex_diam)  # regular hex, circumscribed diameter
            .extrude(leg_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998698/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998698/gpt_generated.step')
