import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        dia = 0.955953
        r = dia / 2.0
        width = 0.295686
    
        trap_base = 0.163062
        trap_h = dia - 0.698688  # per prompt
    
        assert trap_h > 0, "Trapezium height must be positive"
    
        # --- Step 1: Create base cylinder by extruding a circle ---
        result = cq.Workplane("XY").circle(r).extrude(width)
    
        # --- Step 2: Create and cut the trapezium/rectangle notch through entire width ---
        # Notch centered on X and flush with circle top at y=+r
        y_center = r - trap_h / 2.0
        notch = (
            cq.Workplane("XY")
            .center(0, y_center)
            .rect(trap_base, trap_h)
            .extrude(width)
        )
        result = result.cut(notch)
    
        # --- Step 3: Translate as requested ---
        tx, ty, tz = (0.0, width / 2.0, -0.272116)
        result = result.translate((tx, ty, tz))
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Thickness in Z unchanged by translation
        assert abs(bb.zlen - width) < TOL, f"Z thickness: expected {width}, got {bb.zlen}"
    
        # X extent should remain full diameter
        assert abs(bb.xlen - dia) < TOL, f"Overall X: expected {dia}, got {bb.xlen}"
    
        # Y extent should be <= full diameter due to notch, and not absurdly small
        assert bb.ylen <= dia + TOL, f"Overall Y should be <= {dia}, got {bb.ylen}"
        assert bb.ylen >= (dia - trap_h) - 5 * TOL, (
            f"Overall Y too small; expected at least {dia - trap_h}, got {bb.ylen}"
        )
    
        # Translation validation:
        # Z: before translation, solid spans [0,width]; after translation spans [tz, tz+width]
        assert abs(bb.zmin - tz) < TOL, f"Z min after translation: expected {tz}, got {bb.zmin}"
        assert abs(bb.zmax - (tz + width)) < TOL, f"Z max after translation: expected {tz + width}, got {bb.zmax}"
    
        # Y: notch only removes at +Y, so the minimum Y should still be the circle bottom: -r + ty
        expected_ymin = -r + ty
        assert abs(bb.ymin - expected_ymin) < TOL, f"Y min after translation: expected {expected_ymin}, got {bb.ymin}"
    
        # X: symmetric cut about X=0, so xmin/xmax should be centered at tx=0
        assert abs((bb.xmin + bb.xmax) / 2.0 - tx) < TOL, (
            f"X mid after translation: expected {tx}, got {(bb.xmin + bb.xmax)/2.0}"
        )
    
        # Faces: exactly one outer cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 outer cylinder, got {cyl_faces}"
    
        # Volume sanity bounds
        full_cyl_vol = math.pi * r * r * width
        rect_cut_vol = trap_base * trap_h * width  # upper bound on removed volume
        vol = solid.Volume()
        assert vol < full_cyl_vol - 1e-9, f"Volume should be less than full cylinder {full_cyl_vol}, got {vol}"
        assert vol > full_cyl_vol - rect_cut_vol - 1e-6, (
            f"Volume too small; expected > {full_cyl_vol - rect_cut_vol} (cyl minus full rect), got {vol}"
        )
    
        # Planar faces should be more than just top/bottom after notch cut
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 3, f"Planar faces: expected >=3 after notch cut, got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681831/gpt_generated.stl')
