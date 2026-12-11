import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.982759
        W = 0.124138
        cut_L = 0.444828
        H = 0.827586
        z_adjust = 0.077586
    
        remaining_L = L - 2 * cut_L
        TOL = 1e-4
    
        # --- Step 1: Base rectangle sketch (wire only) ---
        base_wire = cq.Workplane("XY").rect(L, W, centered=False)
    
        # --- Debug: Step 1 ---
        bb1 = base_wire.val().BoundingBox()
        print(f"[Step 1 - Base wire] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Base wire] Expected xlen={L:.6f}, ylen={W:.6f}")
        print(f"[Step 1 - Base wire] Faces={base_wire.faces().size()} (expected: 0; it's a wire)")
        print(f"[Step 1 - Base wire] PASS={abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL}")
    
        # --- Step 2: Apply the "two corner cutouts" result as the remaining center rectangle (a face) ---
        # Since each cutout spans full width W, removing left and right ends yields a rectangle of length remaining_L.
        # Place it so the remaining material spans x:[cut_L, cut_L+remaining_L], y:[0,W]
        profile_face = cq.Workplane("XY").center(cut_L + remaining_L/2, W/2).rect(remaining_L, W, centered=True)
    
        # --- Debug: Step 2 ---
        bb2 = profile_face.val().BoundingBox()
        area2 = profile_face.val().Area()
        expected_area2 = remaining_L * W
        print(f"[Step 2 - Remaining profile face] BB xmin={bb2.xmin:.6f}, xmax={bb2.xmax:.6f}, ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f}")
        print(f"[Step 2 - Remaining profile face] Expected x:[{cut_L:.6f},{(cut_L+remaining_L):.6f}], y:[0.000000,{W:.6f}]")
        print(f"[Step 2 - Remaining profile face] Area={area2:.10f}, expected={expected_area2:.10f}")
        print(f"[Step 2 - Remaining profile face] Faces={profile_face.faces().size()} (expected: 0; workplane contains pending wire)")
        print(f"[Step 2 - Remaining profile face] PASS={abs(bb2.xmin - cut_L) < TOL and abs(bb2.xmax - (cut_L+remaining_L)) < TOL and abs(bb2.ymin - 0) < TOL and abs(bb2.ymax - W) < TOL}")
    
        # --- Step 3: Extrude the profile by H ---
        solid = profile_face.extrude(H)
    
        # --- Debug: Step 3 ---
        bb3 = solid.val().BoundingBox()
        vol3 = solid.val().Volume()
        expected_vol3 = expected_area2 * H
        print(f"[Step 3 - Extrude] BB xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        print(f"[Step 3 - Extrude] Expected xlen={remaining_L:.6f}, ylen={W:.6f}, zlen={H:.6f}")
        print(f"[Step 3 - Extrude] Volume={vol3:.10f}, expected={expected_vol3:.10f}")
        print(f"[Step 3 - Extrude] Faces={solid.faces().size()} (expected: 6)")
        print(f"[Step 3 - Extrude] PASS={abs(bb3.xlen-remaining_L) < TOL and abs(bb3.ylen-W) < TOL and abs(bb3.zlen-H) < TOL}")
    
        # --- Step 4: Translate to center w.r.t width (Y) and adjust height (Z) by +z_adjust ---
        # Current Y extents are [0, W] => translate by -W/2 so it becomes [-W/2, +W/2]
        result = solid.translate((0, -W/2, z_adjust))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        cen4 = result.val().Center()
        print(f"[Step 4 - Translate] BB xmin={bb4.xmin:.6f}, xmax={bb4.xmax:.6f}, ymin={bb4.ymin:.6f}, ymax={bb4.ymax:.6f}, zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        print(f"[Step 4 - Translate] Center={cen4.toTuple()}")
        print(f"[Step 4 - Translate] Expected ymin={-W/2:.6f}, ymax={W/2:.6f}, zmin={z_adjust:.6f}, zmax={z_adjust+H:.6f}")
        pass_y = abs(bb4.ymin + W/2) < TOL and abs(bb4.ymax - W/2) < TOL
        pass_z = abs(bb4.zmin - z_adjust) < TOL and abs(bb4.zmax - (z_adjust + H)) < TOL
        print(f"[Step 4 - Translate] PASS={pass_y and pass_z}")
    
        # --- Final object verification ---
        final = result
        bb = final.val().BoundingBox()
        vol = final.val().Volume()
    
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        # Dimensions of resulting shape
        assert abs(bb.xlen - remaining_L) < TOL, f"X length: expected {remaining_L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Positioning checks
        assert abs(bb.ymin + W/2) < TOL, f"Y min: expected {-W/2}, got {bb.ymin}"
        assert abs(bb.ymax - W/2) < TOL, f"Y max: expected {W/2}, got {bb.ymax}"
        assert abs(bb.zmin - z_adjust) < TOL, f"Z min: expected {z_adjust}, got {bb.zmin}"
        assert abs(bb.zmax - (z_adjust + H)) < TOL, f"Z max: expected {z_adjust + H}, got {bb.zmax}"
    
        # Volume check
        expected_vol = remaining_L * W * H
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Topology expectations for a rectangular prism
        assert final.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {final.faces('%Plane').size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00984234/gpt_generated.stl')
