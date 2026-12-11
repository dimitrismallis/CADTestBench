import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        # Main cylinder (large and long)
        D1 = 80.0   # diameter
        H1 = 120.0  # height (long)
    
        # Second cylinder: 1/8 height and 1/4 diameter of first
        D2 = D1 / 4.0
        H2 = H1 / 8.0
    
        # Third cylinder: twice the height and half the diameter of second
        D3 = D2 / 2.0
        H3 = 2.0 * H2
    
        # Slight offset "below center" (negative Y direction)
        y_offset = -0.15 * (D1 / 2.0)  # 15% of main radius downward
    
        TOL = 1e-3
    
        # ---------------- Step 1: Main cylinder ----------------
        r1 = D1 / 2.0
        result = cq.Workplane("XY").cylinder(H1, r1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_bb1 = (D1, D1, H1)
        exp_vol1 = math.pi * (r1**2) * H1
        print("[Step 1 - Main cylinder]")
        print(f"  BoundingBox (x,y,z) = ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) ; expected ~{exp_bb1}")
        print(f"  Volume = {s1.Volume():.3f} ; expected ~{exp_vol1:.3f}")
        print(f"  Faces = {result.faces().size()} ; expected 3 (2 planes + 1 cylinder)")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} ; expected 1")
        print("  " + ("PASS" if (abs(bb1.xlen - D1) < 1e-6 and abs(bb1.zlen - H1) < 1e-6) else "MISMATCH: main cylinder dims"))
    
        # ---------------- Step 2: Second cylinder (offset, on top base) ----------------
        r2 = D2 / 2.0
        z2_center = (H1 / 2.0) + (H2 / 2.0)  # sits on top face of main cylinder
        cyl2 = cq.Workplane("XY").center(0, y_offset).workplane(offset=z2_center).cylinder(H2, r2)
    
        result = result.union(cyl2)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        exp_z2 = H1 + H2
        exp_vol2 = exp_vol1 + (math.pi * (r2**2) * H2)
        print("[Step 2 - Add second cylinder (offset, on top)]")
        print(f"  Second cyl params: D2={D2:.3f}, H2={H2:.3f}, y_offset={y_offset:.3f}")
        print(f"  BoundingBox (x,y,z) = ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) ; expected zlen ~{exp_z2:.3f}")
        print(f"  Volume = {s2.Volume():.3f} ; expected ~{exp_vol2:.3f}")
        print(f"  Total faces = {result.faces().size()} (will vary if faces merge)")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} ; expected 2 (main+second)")
        print("  " + ("PASS" if abs(bb2.zlen - exp_z2) < 1e-6 else "MISMATCH: stacked height after step 2"))
    
        # ---------------- Step 3: Third cylinder (concentric with second, stacked outward) ----------------
        r3 = D3 / 2.0
        z3_center = (H1 / 2.0) + H2 + (H3 / 2.0)  # sits on top of second cylinder
        cyl3 = cq.Workplane("XY").center(0, y_offset).workplane(offset=z3_center).cylinder(H3, r3)
    
        result = result.union(cyl3)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        exp_z3 = H1 + H2 + H3
        exp_vol3 = exp_vol2 + (math.pi * (r3**2) * H3)
        print("[Step 3 - Add third cylinder (concentric with second, stacked outward)]")
        print(f"  Third cyl params: D3={D3:.3f}, H3={H3:.3f}")
        print(f"  BoundingBox (x,y,z) = ({bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f}) ; expected zlen ~{exp_z3:.3f}")
        print(f"  Volume = {s3.Volume():.3f} ; expected ~{exp_vol3:.3f}")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} ; expected 3 (main+second+third)")
        print("  " + ("PASS" if abs(bb3.zlen - exp_z3) < 1e-6 else "MISMATCH: stacked height after step 3"))
    
        # ---------------- Final object verification ----------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Dimensional checks
        assert abs(bb.zlen - (H1 + H2 + H3)) < TOL, (
            f"Overall Z length: expected {H1+H2+H3}, got {bb.zlen}"
        )
        # X and Y extents should still be governed by the main cylinder diameter (since add-ons are smaller)
        assert abs(bb.xlen - D1) < TOL, f"Overall X length: expected {D1}, got {bb.xlen}"
        assert abs(bb.ylen - D1) < TOL, f"Overall Y length: expected {D1}, got {bb.ylen}"
    
        # Volume check (unions only, no overlaps since stacked in Z)
        v_expected = (math.pi * (r1**2) * H1) + (math.pi * (r2**2) * H2) + (math.pi * (r3**2) * H3)
        v_actual = solid.Volume()
        # Tight tolerance because there should be no overlap (touching faces only)
        assert abs(v_actual - v_expected) / v_expected < 1e-4, (
            f"Volume: expected ~{v_expected}, got {v_actual}"
        )
    
        # Cylinder face count: should be 3 cylindrical lateral faces (one per cylinder)
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3, got {cyl_faces}"
    
        # Planar faces: at least 2 (bottom of main, top of third), plus internal step faces (annular planes) likely present
        plane_faces = final.faces("%Plane").size()
        assert plane_faces >= 4, f"Planar faces: expected >=4 (bottom/top + step interfaces), got {plane_faces}"
    
        # Check that the second and third are offset in -Y direction: model COM should have negative Y
        com = cq.Shape.centerOfMass(solid)
        assert com.y < 0, f"Center of mass Y: expected negative due to -Y offset features, got {com.y}"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670268/gpt_generated.stl')
