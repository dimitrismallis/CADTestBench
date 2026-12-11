import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_diameter = 1.5
        outer_radius   = outer_diameter / 2.0   # 0.75
        height         = 0.113636
        hole_diameter  = 0.738636
        hole_radius    = hole_diameter / 2.0    # 0.369318
    
        # --- Step 1: Create solid cylinder ---
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_solid = math.pi * outer_radius**2 * height
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        print(f"[Step 1 - Solid Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Solid Cylinder] Expected bbox: x={outer_diameter:.6f}, y={outer_diameter:.6f}, z={height:.6f}")
        print(f"[Step 1 - Solid Cylinder] Volume: {vol:.6f}, Expected: {expected_vol_solid:.6f}")
        print(f"[Step 1 - Solid Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Solid Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Solid Cylinder] BBox X {'PASS' if abs(bb.xlen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Solid Cylinder] BBox Y {'PASS' if abs(bb.ylen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Solid Cylinder] BBox Z {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Solid Cylinder] Volume {'PASS' if abs(vol - expected_vol_solid) / expected_vol_solid < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Create center through-hole ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_radius**2 * height
        expected_vol_final = expected_vol_solid - hole_vol
        face_count2 = result.faces().size()
        cyl_faces2  = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Center Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Center Hole] Expected bbox: x={outer_diameter:.6f}, y={outer_diameter:.6f}, z={height:.6f}")
        print(f"[Step 2 - Center Hole] Volume: {vol2:.6f}, Expected: {expected_vol_final:.6f}")
        print(f"[Step 2 - Center Hole] Face count: {face_count2} (expected 4: top annulus, bottom annulus, outer cyl, inner cyl)")
        print(f"[Step 2 - Center Hole] Cylindrical faces: {cyl_faces2} (expected 2: outer + inner)")
        print(f"[Step 2 - Center Hole] BBox X {'PASS' if abs(bb2.xlen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center Hole] BBox Y {'PASS' if abs(bb2.ylen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center Hole] BBox Z {'PASS' if abs(bb2.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center Hole] Volume {'PASS' if abs(vol2 - expected_vol_final) / expected_vol_final < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Center Hole] Cyl faces {'PASS' if cyl_faces2 == 2 else 'MISMATCH'}")
    
        # Check hole exists: a point at center should be outside the solid
        center_point = (0.0, 0.0, height / 2.0)
        is_inside = result.val().isInside(center_point)
        print(f"[Step 2 - Center Hole] Center point inside solid: {is_inside} (expected False — hole present)")
        print(f"[Step 2 - Center Hole] Hole check {'PASS' if not is_inside else 'MISMATCH — no hole!'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - outer_diameter) < TOL, \
            f"BBox X: expected {outer_diameter}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - outer_diameter) < TOL, \
            f"BBox Y: expected {outer_diameter}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb_f.zlen}"
    
        # Volume check (within 1%)
        solid_vol   = math.pi * outer_radius**2 * height
        h_vol       = math.pi * hole_radius**2 * height
        exp_vol     = solid_vol - h_vol
        actual_vol  = result.val().Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.01, \
            f"Volume: expected ~{exp_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 4 faces (top annulus, bottom annulus, outer cylinder, inner cylinder)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical face count: 2 (outer wall + inner hole wall)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Hole verification: center of cylinder should be outside the solid
        assert not result.val().isInside((0.0, 0.0, height / 2.0)), \
            "Center point should be outside solid (hole should exist at center)"
    
        # Outer wall check: a point on the outer radius should be on the boundary (just inside)
        inner_check = result.val().isInside((hole_radius * 0.5, 0.0, height / 2.0))
        assert not inner_check, \
            f"Point inside hole region should be outside solid, got isInside={inner_check}"
    
        outer_check = result.val().isInside((outer_radius * 0.9, 0.0, height / 2.0))
        assert outer_check, \
            f"Point in annular region should be inside solid, got isInside={outer_check}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670817/gpt_generated.stl')
