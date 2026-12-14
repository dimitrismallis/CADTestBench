import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        lower_h = 0.2727275           # "rectangular" lower part height
        bottom_len = 0.477273         # bottom length
        top_base_len = 0.204545       # triangle base length (also top width at y=lower_h to keep 5 corners)
        prism_w = 0.75                # extrusion distance along +Z
    
        # Triangle height not specified: choose deterministic value
        tri_h = top_base_len / 2.0
    
        H = lower_h
        Lb = bottom_len
        Lt = top_base_len
    
        # 5-vertex pentagon (counterclockwise):
        # bottom-left, bottom-right, right-shoulder (at y=H with width Lt),
        # apex, left-shoulder
        pts = [
            (-Lb / 2.0, 0.0),          # p0 bottom-left
            ( Lb / 2.0, 0.0),          # p1 bottom-right
            ( Lt / 2.0, H),            # p2 right shoulder
            ( 0.0, H + tri_h),         # p3 apex
            (-Lt / 2.0, H),            # p4 left shoulder
        ]
    
        # --- Step 1: Create 2D pentagon wire on XY plane ---
        wp2d = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        thin = wp2d.extrude(0.001)
        bb1 = thin.val().BoundingBox()
        exp_x = Lb
        exp_y = H + tri_h
        # area of lower trapezoid + triangle
        area_trap = (H * (Lb + Lt) / 2.0)
        area_tri = 0.5 * Lt * tri_h
        area_expected = area_trap + area_tri
        print(f"[Step 1 - 2D profile via thin extrude] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - 2D profile] Expected xlen≈{exp_x:.6f}, ylen≈{exp_y:.6f}, zlen≈0.001000")
        print(f"[Step 1 - 2D profile] Volume(thin)={thin.val().Volume():.9f}, expected≈{area_expected*0.001:.9f}")
        print(f"[Step 1 - 2D profile] Faces(thin)={thin.faces().size()} (expected 7: 5 sides + top + bottom)")
        print(f"[Step 1 - 2D profile] PASS? {abs(bb1.xlen-exp_x)<1e-5 and abs(bb1.ylen-exp_y)<1e-5}")
    
        # Rebuild clean 2D profile
        wp2d = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude to make pentagonal prism ---
        result = wp2d.extrude(prism_w)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        vol_expected = area_expected * prism_w
        print(f"[Step 2 - Extrude prism] BB xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude prism] Expected BB xlen≈{exp_x:.6f}, ylen≈{exp_y:.6f}, zlen≈{prism_w:.6f}")
        print(f"[Step 2 - Extrude prism] Volume={vol2:.9f}, expected≈{vol_expected:.9f}")
        print(f"[Step 2 - Extrude prism] Faces={result.faces().size()} (expected 7)")
        print(f"[Step 2 - Extrude prism] Planar faces={result.faces('%Plane').size()} (expected 7)")
        print(f"[Step 2 - Extrude prism] PASS? {abs(bb2.zlen-prism_w)<1e-6 and abs(vol2-vol_expected)/vol_expected < 1e-3}")
    
        # --- Final object verification ---
        TOL = 1e-6
        REL_VOL_TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - Lb) < 1e-5, f"Overall X length: expected {Lb}, got {bb.xlen}"
        assert abs(bb.ylen - (H + tri_h)) < 1e-5, f"Overall Y height: expected {H+tri_h}, got {bb.ylen}"
        assert abs(bb.zlen - prism_w) < TOL, f"Extrusion (Z) width: expected {prism_w}, got {bb.zlen}"
    
        # Placement checks
        assert abs((bb.xmin + bb.xmax) / 2.0) < 1e-8, f"X centering: expected center at 0, got {(bb.xmin+bb.xmax)/2.0}"
        assert abs(bb.ymin - 0.0) < 1e-8, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.zmin - 0.0) < 1e-8, f"Z min: expected 0, got {bb.zmin}"
    
        # Topology checks for a pentagonal prism: 5 side faces + top + bottom = 7 planar faces total
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 7, f"Faces: expected 7 for a pentagonal prism, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 7, f"Planar faces: expected 7, got {result.faces('%Plane').size()}"
    
        # Volume check against analytical expectation
        vol_actual = solid.Volume()
        assert abs(vol_actual - vol_expected) / vol_expected < REL_VOL_TOL, (
            f"Volume: expected ~{vol_expected}, got {vol_actual}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670105/gpt_generated.stl')
