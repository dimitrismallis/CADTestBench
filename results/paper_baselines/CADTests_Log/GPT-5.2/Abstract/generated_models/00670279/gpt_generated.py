import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_d = 40.0
        inner_d = 20.0
        length_y = 30.0  # desired extent along +Y from y=0 to y=+length_y
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create ring profile (annulus) on XZ plane ---
        # XZ plane produces a profile whose normal may be +Y or -Y depending on plane definition.
        ring_profile = (
            cq.Workplane("XZ")
            .circle(outer_r)
            .circle(inner_r)
        )
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Ring profile] Workplane stack size:", ring_profile.size())
        print("[Step 1 - Ring profile] Faces (expected 0 before extrusion):", ring_profile.faces().size())
        print("[Step 1 - Ring profile] Solids (expected 0 before extrusion):", ring_profile.solids().size())
        print("[Step 1 - Ring profile] PASS" if ring_profile.solids().size() == 0 else "MISMATCH: unexpected solid exists")
    
        # --- Step 2: Extrude ring along +Y ---
        # If the workplane normal points -Y, a positive extrude goes -Y.
        # So we extrude with negative distance to force the solid to extend in +Y.
        result = ring_profile.extrude(-length_y)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_x = outer_d
        expected_z = outer_d
        expected_y = length_y
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * length_y
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected BB:  x={expected_x:.3f}, y={expected_y:.3f}, z={expected_z:.3f}")
        print(f"[Step 2 - Extrude] y-range: ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f} (expected approx 0..{length_y:.3f})")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.3f}")
        print(f"[Step 2 - Extrude] Expected volume (annulus*len): {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (typical: 4 -> 2 planar + 2 cylindrical)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 2 -> inner+outer)")
        pos_y_faces = result.faces("+Y").size()
        neg_y_faces = result.faces("-Y").size()
        print(f"[Step 2 - Extrude] +Y planar end faces: {pos_y_faces} (expected: 1)")
        print(f"[Step 2 - Extrude] -Y planar end faces: {neg_y_faces} (expected: 1)")
    
        bb_ok = (abs(bb.xlen - expected_x) < 0.05 and abs(bb.ylen - expected_y) < 0.05 and abs(bb.zlen - expected_z) < 0.05)
        yrange_ok = (abs(bb.ymin - 0.0) < 0.05 and abs(bb.ymax - length_y) < 0.05)
        vol_ok = abs(solid.Volume() - expected_vol) / expected_vol < 0.01
        cyl_ok = (cyl_faces == 2)
        ends_ok = (pos_y_faces == 1 and neg_y_faces == 1)
        print("[Step 2 - Extrude] " + ("PASS" if (bb_ok and yrange_ok and vol_ok and cyl_ok and ends_ok) else "MISMATCH: unexpected BB/yrange/volume/faces"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(bb.xlen - outer_d) < 0.05, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.zlen - outer_d) < 0.05, f"Overall Z: expected {outer_d}, got {bb.zlen}"
        assert abs(bb.ylen - length_y) < 0.05, f"Overall Y thickness: expected {length_y}, got {bb.ylen}"
    
        # Ensure it actually spans from y≈0 to y≈+length_y
        assert abs(bb.ymin - 0.0) < 0.05, f"Y min: expected ~0, got {bb.ymin}"
        assert abs(bb.ymax - length_y) < 0.05, f"Y max: expected ~{length_y}, got {bb.ymax}"
    
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * length_y
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        pos_y_faces = result.faces("+Y").size()
        neg_y_faces = result.faces("-Y").size()
        assert pos_y_faces == 1, f"+Y end faces: expected 1, got {pos_y_faces}"
        assert neg_y_faces == 1, f"-Y end faces: expected 1, got {neg_y_faces}"
    
        c = solid.Center()
        assert abs(c.x) < 0.05, f"Center X: expected ~0, got {c.x}"
        assert abs(c.z) < 0.05, f"Center Z: expected ~0, got {c.z}"
        assert abs(c.y - length_y / 2.0) < 0.05, f"Center Y: expected ~{length_y/2.0}, got {c.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670279/gpt_generated.stl')
