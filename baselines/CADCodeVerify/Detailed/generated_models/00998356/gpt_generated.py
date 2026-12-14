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
        base = 1.19143
        height = 0.85714
        bottom_fillet_r = 0.094286
        bottom_fillet_outer_d = 0.214604
        top_flat_height = 0.85714  # height from base to flat edge
        hole_d = 0.094286
        thickness = 0.085714
    
        # Triangle vertices (isosceles, base centered at y=0)
        v1 = (-base/2, 0)
        v2 = (base/2, 0)
        v3 = (0, height)
    
        # Calculate the top flat edge: cut off the tip by a small amount (e.g., 0.1*height)
        # Let's make the flat edge at y = height - flat_cut, with flat_cut small
        flat_cut = 0.07  # how much to cut off the tip
        flat_y = height - flat_cut
        # Find intersection points of triangle sides with y = flat_y
        # Side v1-v3: x = (flat_y - v1[1]) * (v3[0] - v1[0])/(v3[1] - v1[1]) + v1[0]
        x_left = (flat_y - v1[1]) * (v3[0] - v1[0])/(v3[1] - v1[1]) + v1[0]
        x_right = (flat_y - v2[1]) * (v3[0] - v2[0])/(v3[1] - v2[1]) + v2[0]
        flat_left = (x_left, flat_y)
        flat_right = (x_right, flat_y)
    
        # Sketch the triangle with bottom fillets and top flat
        s = (
            cq.Sketch()
            .segment(v1, v2)
            .segment(v2, flat_right)
            .segment(flat_right, flat_left)
            .segment(flat_left, v1)
            .vertices([v1, v2]).fillet(bottom_fillet_r)
            .assemble()
        )
    
        # Positions for the three holes (slightly inset from corners)
        # Bottom left and right: move inward along the base by the fillet radius + offset
        hole_offset = 0.13  # distance from each corner along the triangle sides
        # Bottom left
        angle_left = math.atan2(v3[1] - v1[1], v3[0] - v1[0])
        hole1 = (v1[0] + hole_offset * math.cos(angle_left), v1[1] + hole_offset * math.sin(angle_left))
        # Bottom right
        angle_right = math.atan2(v3[1] - v2[1], v3[0] - v2[0])
        hole2 = (v2[0] + hole_offset * math.cos(angle_right), v2[1] + hole_offset * math.sin(angle_right))
        # Top flat: place hole at midpoint of flat edge, slightly down from flat
        flat_mid = ((flat_left[0] + flat_right[0]) / 2, flat_y - 0.09)
        hole3 = flat_mid
    
        # Build the 3D object
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(thickness)
            # Add holes
            .faces(">Z").workplane()
            .pushPoints([hole1, hole2, hole3])
            .hole(hole_d)
        )
    
        # Cut a rectangular section from the top flat edge
        # Rectangle width: about 0.3*base, height: 0.13, centered on flat edge
        rect_w = 0.3 * base
        rect_h = 0.13
        rect_y = flat_y - rect_h/2
        result = (
            result.faces(">Z").workplane()
            .center(0, rect_y)
            .rect(rect_w, rect_h)
            .cutBlind(-thickness)
        )
    
        # Cut a cylindrical hole near the base center
        # Place it at (0, 0.13) (a bit above the base)
        cyl_hole_center = (0, 0.13)
        cyl_hole_d = 0.13
        result = (
            result.faces(">Z").workplane()
            .center(*cyl_hole_center)
            .hole(cyl_hole_d)
        )
    
        # Final orientation: rotate so base is along X, flat edge up, and translate to Z=0
        # (Already in this orientation, but let's ensure Z=0 at base)
        # The base is at y=0, so no translation needed unless user wants it elsewhere.
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998356/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998356/gpt_generated.step')
