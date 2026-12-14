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
        outer_radius = 15.0
        inner_radius = 10.0
        height = 80.0
        mid_z = height / 2.0  # z=40 (cylinder centered at z=0 goes from -40 to +40)
    
        # --- Step 1: Create the outer solid cylinder ---
        outer_cyl = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = outer_cyl.val().BoundingBox()
        vol = outer_cyl.val().Volume()
        expected_vol = math.pi * outer_radius**2 * height
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected bbox: {2*outer_radius:.2f} x {2*outer_radius:.2f} x {height:.2f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.zlen - height) < 0.1 and abs(bb.xlen - 2*outer_radius) < 0.1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the inner cylinder (to be subtracted) ---
        inner_cyl = cq.Workplane("XY").cylinder(height, inner_radius)
    
        # --- Debug: Step 2 ---
        bb2 = inner_cyl.val().BoundingBox()
        vol2 = inner_cyl.val().Volume()
        expected_vol2 = math.pi * inner_radius**2 * height
        print(f"[Step 2 - Inner Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Inner Cylinder] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Inner Cylinder] {'PASS' if abs(bb2.zlen - height) < 0.1 and abs(bb2.xlen - 2*inner_radius) < 0.1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Subtract inner from outer to create hollow cylinder (tube) ---
        hollow_cyl = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = hollow_cyl.val().BoundingBox()
        vol3 = hollow_cyl.val().Volume()
        expected_vol3 = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count = hollow_cyl.faces().size()
        cyl_faces = hollow_cyl.faces("%Cylinder").size()
        print(f"[Step 3 - Hollow Cylinder] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Hollow Cylinder] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Hollow Cylinder] Total faces: {face_count}, Cylindrical faces: {cyl_faces}")
        print(f"[Step 3 - Hollow Cylinder] {'PASS' if abs(vol3 - expected_vol3)/expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Create a semi-circular cutter at the middle of the cylinder ---
        # The cutter is a cylinder oriented along the Y-axis, placed at z=0 (mid-height),
        # but we only want to cut a SEMI-circle (half cylinder).
        # Strategy: create a full cylinder cutter along Y-axis with radius > outer_radius,
        # then intersect with a box that covers only x >= 0 side (positive X half).
        # This gives a half-cylinder cutter that removes a semi-circular notch.
    
        # Full cylinder cutter along Y-axis (radius slightly larger than outer_radius)
        cutter_radius = outer_radius + 2.0  # 17mm, ensures full cut through wall
        cutter_length = 2 * outer_radius + 4.0  # long enough to span the full diameter
    
        # Create a cylinder along Y-axis at z=0 (mid-height of our tube)
        full_cutter = (
            cq.Workplane("XZ")  # XZ plane, so cylinder axis is along Y
            .cylinder(cutter_length, cutter_radius)
        )
    
        # --- Debug: Step 4a - Full cutter ---
        bb4a = full_cutter.val().BoundingBox()
        print(f"[Step 4a - Full Cutter] BoundingBox: x={bb4a.xlen:.2f}, y={bb4a.ylen:.2f}, z={bb4a.zlen:.2f}")
        print(f"[Step 4a - Full Cutter] Center: {full_cutter.val().Center()}")
    
        # Create a box to keep only the +X half (x >= 0)
        # Box covers x: 0 to cutter_radius+1, y: full span, z: full span
        half_box = (
            cq.Workplane("XY")
            .box(cutter_radius + 1, cutter_length + 2, cutter_radius * 2 + 2,
                 centered=(False, True, True))
        )
    
        # --- Debug: Step 4b - Half box ---
        bb4b = half_box.val().BoundingBox()
        print(f"[Step 4b - Half Box] BoundingBox: x={bb4b.xlen:.2f}, y={bb4b.ylen:.2f}, z={bb4b.zlen:.2f}")
        print(f"[Step 4b - Half Box] xmin={bb4b.xmin:.2f}, xmax={bb4b.xmax:.2f}")
    
        # Intersect full cutter with half box to get semi-circular cutter
        semi_cutter = full_cutter.intersect(half_box)
    
        # --- Debug: Step 4c - Semi-circular cutter ---
        bb4c = semi_cutter.val().BoundingBox()
        vol4c = semi_cutter.val().Volume()
        expected_semi_vol = 0.5 * math.pi * cutter_radius**2 * cutter_length
        print(f"[Step 4c - Semi Cutter] BoundingBox: x={bb4c.xlen:.2f}, y={bb4c.ylen:.2f}, z={bb4c.zlen:.2f}")
        print(f"[Step 4c - Semi Cutter] Volume: {vol4c:.2f}, Expected ~{expected_semi_vol:.2f}")
        print(f"[Step 4c - Semi Cutter] xmin={bb4c.xmin:.2f}, xmax={bb4c.xmax:.2f}")
        print(f"[Step 4c - Semi Cutter] {'PASS' if abs(bb4c.xmin) < 0.1 else 'MISMATCH: xmin should be ~0'}")
    
        # --- Step 5: Cut the semi-circular shape from the hollow cylinder ---
        result = hollow_cyl.cut(semi_cutter)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        face_count5 = result.faces().size()
        cyl_faces5 = result.faces("%Cylinder").size()
        plane_faces5 = result.faces("%Plane").size()
    
        # Volume after cut: hollow cylinder volume minus the intersection of semi-cutter with hollow cylinder
        # The semi-cutter intersects the hollow cylinder wall at mid-height
        # Approximate: hollow_vol - (annular area * cutter_length portion that overlaps)
        print(f"[Step 5 - Final Cut] BoundingBox: x={bb5.xlen:.2f}, y={bb5.ylen:.2f}, z={bb5.zlen:.2f}")
        print(f"[Step 5 - Final Cut] Volume: {vol5:.2f} (should be less than {expected_vol3:.2f})")
        print(f"[Step 5 - Final Cut] Total faces: {face_count5}")
        print(f"[Step 5 - Final Cut] Cylindrical faces: {cyl_faces5}")
        print(f"[Step 5 - Final Cut] Planar faces: {plane_faces5}")
        print(f"[Step 5 - Final Cut] {'PASS' if vol5 < expected_vol3 else 'MISMATCH: volume should decrease after cut'}")
        print(f"[Step 5 - Final Cut] {'PASS' if abs(bb5.zlen - height) < 0.1 else 'MISMATCH: height should remain'}")
    
        # Check that the semi-circular notch is present: point at (outer_radius-1, 0, 0)
        # should be OUTSIDE the solid (it was cut away)
        test_point_cut = (outer_radius - 1, 0, 0)  # inside the wall, at mid-height, +X side
        test_point_intact = (-(outer_radius - 1), 0, 0)  # inside the wall, at mid-height, -X side
        solid_shape = result.val()
        is_cut_away = not solid_shape.isInside(test_point_cut)
        is_intact = solid_shape.isInside(test_point_intact)
        print(f"[Step 5 - Final Cut] Point {test_point_cut} cut away: {is_cut_away} (expected True)")
        print(f"[Step 5 - Final Cut] Point {test_point_intact} intact: {is_intact} (expected True)")
        print(f"[Step 5 - Final Cut] {'PASS' if is_cut_away and is_intact else 'MISMATCH: semi-circular cut not as expected'}")
    
        # --- Final object verification ---
        TOL = 0.5
        bb_final = result.val().BoundingBox()
    
        # Overall height should remain the same
        assert abs(bb_final.zlen - height) < TOL, \
            f"Height: expected {height}, got {bb_final.zlen}"
    
        # Overall X and Y extents should remain the same (outer diameter)
        assert abs(bb_final.xlen - 2 * outer_radius) < TOL, \
            f"X extent: expected {2*outer_radius}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - 2 * outer_radius) < TOL, \
            f"Y extent: expected {2*outer_radius}, got {bb_final.ylen}"
    
        # Volume should be less than hollow cylinder (material was removed)
        hollow_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        assert result.val().Volume() < hollow_vol, \
            f"Volume should be less than hollow cylinder {hollow_vol:.2f}, got {result.val().Volume():.2f}"
    
        # Volume should be positive (solid still exists)
        assert result.val().Volume() > 0, \
            f"Volume should be positive, got {result.val().Volume():.2f}"
    
        # Should have cylindrical faces (inner and outer walls, plus semi-circular cut surface)
        assert result.faces("%Cylinder").size() >= 2, \
            f"Expected at least 2 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # The semi-circular notch: point in +X wall at mid-height should be outside
        solid_shape = result.val()
        assert not solid_shape.isInside((outer_radius - 1, 0, 0)), \
            f"Point (outer_radius-1, 0, 0) should be outside (cut away), but is inside"
    
        # The -X side wall at mid-height should still be intact
        assert solid_shape.isInside((-outer_radius + 1, 0, 0)), \
            f"Point (-outer_radius+1, 0, 0) should be inside (intact wall), but is outside"
    
        # Top and bottom of cylinder should be intact
        assert solid_shape.isInside((0, outer_radius - 1, height/2 - 2)), \
            f"Point near top should be inside"
        assert solid_shape.isInside((0, outer_radius - 1, -(height/2 - 2))), \
            f"Point near bottom should be inside"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520402/gpt_generated.stl')
