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
        rect_w = 1.30586
        rect_h = 0.616516
        total_h = 1.25576
        tri_h = total_h - rect_h
        tri_base = rect_w
    
        cut_base = 0.019678
        cut_height = 0.101205
    
        extrude_h = 0.023051
    
        # Build the pentagon profile as a polyline
        # Start at bottom left after cut
        pts = [
            (cut_base, 0),  # bottom left after cut
            (rect_w - cut_base, 0),  # bottom right after cut
            (rect_w, cut_height),  # bottom right triangle tip
            (rect_w, rect_h),  # top right of rectangle
            (rect_w/2, rect_h + tri_h),  # triangle top
            (0, rect_h),  # top left of rectangle
            (0, cut_height),  # bottom left triangle tip
            (cut_base, 0),  # close loop
        ]
    
        # Create the 2D profile
        wp = cq.Workplane("XY").polyline(pts).close()
    
        # Extrude to thickness
        plate = wp.extrude(extrude_h)
    
        # Center of the plate before transform:
        # X: (rect_w/2), Y: (total_h/2), Z: extrude_h/2
        center_x = rect_w / 2
        center_y = total_h / 2
        center_z = extrude_h / 2
    
        # After rotation, the center moves:
        # Rotating (cx, cy) by -90°: (cy, -cx)
        rotated_center_x = center_y
        rotated_center_y = -center_x
    
        # Compute translation needed
        target_x = 0.605354
        target_y = -0.75
        target_z = 0
    
        dx = target_x - rotated_center_x
        dy = target_y - rotated_center_y
        dz = target_z - center_z
    
        plate = (
            plate
            .rotate((0,0,0), (0,0,1), -90)
            .translate((dx, dy, dz))
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997616/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997616/gpt_generated.step')
