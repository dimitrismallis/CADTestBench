import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-6
    
        # Parameters (units as given)
        side = 1.5
        height = 0.1125
        hole_d = 0.15
        hole_r = hole_d / 2.0
    
        # --- Step 1: Base square plate 1.5 x 1.5 extruded to 0.1125 ---
        result = cq.Workplane("XY").rect(side, side).extrude(height)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        expected_vol1 = side * side * height
        print("[Step 1 - Base extrude] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected ({side:.6f}, {side:.6f}, {height:.6f})")
        print(f"[Step 1 - Base extrude] Volume: {solid1.Volume():.9f} expected {expected_vol1:.9f}")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()} expected 6")
        dims_ok_1 = (abs(bb1.xlen - side) < 1e-4 and abs(bb1.ylen - side) < 1e-4 and abs(bb1.zlen - height) < 1e-4)
        vol_ok_1 = abs(solid1.Volume() - expected_vol1) / expected_vol1 < 1e-6
        print(f"[Step 1 - Base extrude] {'PASS' if (dims_ok_1 and vol_ok_1) else 'MISMATCH: base dimensions/volume'}")
    
        # --- Step 2: Center through-hole, diameter 0.15 ---
        # Use top face workplane; default origin projects to center for this symmetric solid.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_hole_vol = math.pi * (hole_r ** 2) * height
        expected_vol2 = expected_vol1 - expected_hole_vol
        cyl_faces = result.faces("%CYLINDER").size()
        print("[Step 2 - Center hole] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"expected unchanged ({side:.6f}, {side:.6f}, {height:.6f})")
        print(f"[Step 2 - Center hole] Volume: {solid2.Volume():.9f} expected {expected_vol2:.9f}")
        print(f"[Step 2 - Center hole] Cylindrical faces: {cyl_faces} expected 1")
        dims_ok_2 = (abs(bb2.xlen - side) < 1e-4 and abs(bb2.ylen - side) < 1e-4 and abs(bb2.zlen - height) < 1e-4)
        vol_ok_2 = abs(solid2.Volume() - expected_vol2) / expected_vol2 < 1e-4
        cyl_ok_2 = (cyl_faces == 1)
        print(f"[Step 2 - Center hole] {'PASS' if (dims_ok_2 and vol_ok_2 and cyl_ok_2) else 'MISMATCH: hole or resulting geometry'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - side) < 1e-4, f"X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < 1e-4, f"Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-4, f"Z height: expected {height}, got {bb.zlen}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole presence: should create one cylindrical face
        cyl_faces_final = result.faces("%CYLINDER").size()
        assert cyl_faces_final == 1, f"Cylindrical faces: expected 1 (one through-hole wall), got {cyl_faces_final}"
    
        # Volume check (base minus cylindrical hole)
        expected_vol = expected_vol1 - expected_hole_vol
        actual_vol = final_solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Centered hole sanity check: a point at the centerline should be void inside the hole
        # Use a point in the middle of thickness; it should NOT be inside the solid due to the hole.
        center_point = (0.0, 0.0, height / 2.0)
        assert not final_solid.isInside(center_point, tolerance=1e-7), (
            f"Center point {center_point} should be inside the hole (void), but isInside returned True"
        )
    
        # And a point away from the hole but within the plate should be inside solid
        off_center_point = (side * 0.4, 0.0, height / 2.0)  # 0.6mm from center, > hole_r
        assert final_solid.isInside(off_center_point, tolerance=1e-7), (
            f"Off-center point {off_center_point} should be inside solid, but isInside returned False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672804/gpt_generated.stl')
