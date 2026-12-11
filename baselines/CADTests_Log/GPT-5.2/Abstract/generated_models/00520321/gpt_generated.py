import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        W = 20.0
        L = 2.0 * W
        H = 10.0
    
        cyl_d = W / 4.0
        cyl_r = cyl_d / 2.0
        cyl_h = H / 4.0  # short
    
        cyl_spacing = L / 2.0
        x_off = cyl_spacing / 2.0
        y_off = 0.0
    
        TOL = 1e-2
    
        # --- Step 1: Base prism ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = base.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * H
        print("[Step 1 - Base prism] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {L:.2f}, {W:.2f}, {H:.2f})")
        print(f"[Step 1 - Base prism] Volume: {s1.Volume():.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base prism] Faces: {base.faces().size()} (expected 6)")
        print("[Step 1 - Base prism] " +
              ("PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL) else "MISMATCH: base dimensions"))
    
        # --- Step 2: Two studs (cylinders) attached to bottom face ---
        # Define bottom plane z and build each stud from its bottom upward, so placement is exact.
        z_base_bottom = -H / 2.0
        z_stud_bottom = z_base_bottom - cyl_h  # studs extend downward from base
    
        stud1 = cq.Workplane("XY", origin=(-x_off, y_off, z_stud_bottom)).circle(cyl_r).extrude(cyl_h, combine=False)
        stud2 = cq.Workplane("XY", origin=( x_off, y_off, z_stud_bottom)).circle(cyl_r).extrude(cyl_h, combine=False)
    
        studs = stud1.union(stud2)
        result = base.union(studs)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
    
        expected_zlen2 = H + cyl_h
        expected_zmin2 = -H/2.0 - cyl_h
        expected_zmax2 = H/2.0
    
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        expected_vol2 = expected_vol1 + 2.0 * cyl_vol
    
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Add cylinders] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected zlen {expected_zlen2:.2f})")
        print(f"[Step 2 - Add cylinders] zmin={bb2.zmin:.2f} (expected {expected_zmin2:.2f}), zmax={bb2.zmax:.2f} (expected {expected_zmax2:.2f})")
        print(f"[Step 2 - Add cylinders] Volume: {s2.Volume():.2f} (expected {expected_vol2:.2f})")
        print(f"[Step 2 - Add cylinders] Cylindrical faces: {cyl_faces} (expected >= 2)")
        print("[Step 2 - Add cylinders] " +
              ("PASS" if (abs(bb2.zlen - expected_zlen2) < TOL and abs(bb2.zmin - expected_zmin2) < TOL and abs(bb2.zmax - expected_zmax2) < TOL)
               else "MISMATCH: studs placement/union"))
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z height: expected {H + cyl_h}, got {bb.zlen}"
    
        assert abs(bb.zmax - (H / 2.0)) < TOL, f"zmax: expected {H/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-H / 2.0 - cyl_h)) < TOL, f"zmin: expected {-H/2.0 - cyl_h}, got {bb.zmin}"
    
        expected_total_vol = expected_vol1 + 2.0 * cyl_vol
        actual_vol = final_solid.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, (
            f"Volume: expected {expected_total_vol}, got {actual_vol}"
        )
    
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, f"Cylindrical face count: expected >= 2 (two cylinders), got {cyl_face_count}"
    
        com = cq.Shape.centerOfMass(final_solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520321/gpt_generated.stl')
