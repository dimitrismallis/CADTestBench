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
        # --- Input dimensions (meters) ---
        base_w_m = 0.767871
        top_w_m  = 1.04978
        height_m = 0.576632
        length_m = 0.012814  # extrusion length
    
        # --- Convert to mm (CadQuery default) ---
        base_w = base_w_m * 1000.0
        top_w  = top_w_m * 1000.0
        height = height_m * 1000.0
        length = length_m * 1000.0
    
        # --- Build centered isosceles trapezoid in XY ---
        # Place trapezoid symmetrically about X=0.
        # Base at y = -height/2, top at y = +height/2.
        yb = -height / 2.0
        yt =  height / 2.0
    
        p1 = (-base_w / 2.0, yb)
        p2 = ( base_w / 2.0, yb)
        p3 = ( top_w  / 2.0, yt)
        p4 = (-top_w  / 2.0, yt)
    
        profile = (
            cq.Workplane("XY")
            .polyline([p1, p2, p3, p4])
            .close()
        )
    
        # Extrude along +Z by "length"
        solid = profile.extrude(length, combine=True)
    
        # --- Orientation / centering adjustments ---
        # The solid is already centered in X/Y by construction.
        # By default extrude is from Z=0 to +length, so center in Z if desired:
        solid = solid.translate((0, 0, -length / 2.0))
    
        # "Rotated for proper orientation" (editable):
        # Commonly one might want the extrusion to run along Y or X instead of Z.
        # Default here: rotate 90° about X so thickness points along +Y.
        rot_x_deg = 90.0
        rot_y_deg = 0.0
        rot_z_deg = 0.0
    
        solid = solid.rotate((0, 0, 0), (1, 0, 0), rot_x_deg)
        solid = solid.rotate((0, 0, 0), (0, 1, 0), rot_y_deg)
        solid = solid.rotate((0, 0, 0), (0, 0, 1), rot_z_deg)
    
        # Additional translation adjustments (editable; set to 0 if none):
        tx = 0.0
        ty = 0.0
        tz = 0.0
        solid = solid.translate((tx, ty, tz))
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520570/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520570/gpt_generated.step')
