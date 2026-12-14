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
        outer_r = 20.0
        inner_r = 14.0
        height  = 40.0
        cut_angle_deg = 90.0   # sector to remove (degrees)
        cut_angle_rad = math.radians(cut_angle_deg)
    
        # --- Step 1: Create outer solid cylinder ---
        outer_cyl = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Debug: Step 1 ---
        bb = outer_cyl.val().BoundingBox()
        vol = outer_cyl.val().Volume()
        expected_vol = math.pi * outer_r**2 * height
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected bbox: {2*outer_r:.2f} x {2*outer_r:.2f} x {height:.2f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.xlen - 2*outer_r) < 0.1 and abs(bb.zlen - height) < 0.1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create inner solid cylinder (to subtract) ---
        inner_cyl = cq.Workplane("XY").cylinder(height, inner_r)
    
        # --- Debug: Step 2 ---
        bb2 = inner_cyl.val().BoundingBox()
        vol2 = inner_cyl.val().Volume()
        expected_vol2 = math.pi * inner_r**2 * height
        print(f"[Step 2 - Inner Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Inner Cylinder] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Inner Cylinder] {'PASS' if abs(bb2.xlen - 2*inner_r) < 0.1 else 'MISMATCH'}")
    
        # --- Step 3: Subtract inner cylinder from outer → hollow cylinder (pipe ring) ---
        hollow = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = hollow.val().BoundingBox()
        vol3 = hollow.val().Volume()
        expected_vol3 = math.pi * (outer_r**2 - inner_r**2) * height
        print(f"[Step 3 - Hollow Cylinder] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Hollow Cylinder] Volume: {vol3:.4f}, Expected: {expected_vol3:.4f}")
        cyl_faces = hollow.faces("%Cylinder").size()
        print(f"[Step 3 - Hollow Cylinder] Cylindrical faces: {cyl_faces} (expected 2: inner + outer)")
        print(f"[Step 3 - Hollow Cylinder] Total faces: {hollow.faces().size()}")
        print(f"[Step 3 - Hollow Cylinder] {'PASS' if abs(vol3 - expected_vol3)/expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Build the sector cut wedge ---
        # We'll create a 2D sector profile on XY plane:
        # - Start at origin
        # - Line to (big_r, 0)
        # - Arc sweeping cut_angle_deg
        # - Line back to origin
        # Then extrude it taller than the cylinder to ensure full cut
        big_r = outer_r + 5.0   # slightly larger than outer radius
        cut_height = height + 2.0  # slightly taller to ensure clean cut
    
        # Build sector as a closed wire: origin → (big_r,0) → arc → origin
        # The sector spans from 0° to cut_angle_deg (90°)
        # Arc midpoint at cut_angle/2
        mid_angle = cut_angle_rad / 2.0
        arc_mid_x = big_r * math.cos(mid_angle)
        arc_mid_y = big_r * math.sin(mid_angle)
        end_x = big_r * math.cos(cut_angle_rad)
        end_y = big_r * math.sin(cut_angle_rad)
    
        sector_wire = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(big_r, 0)
            .threePointArc((arc_mid_x, arc_mid_y), (end_x, end_y))
            .close()
        )
    
        # --- Debug: Step 4 ---
        print(f"[Step 4 - Sector Wire] Arc midpoint: ({arc_mid_x:.3f}, {arc_mid_y:.3f})")
        print(f"[Step 4 - Sector Wire] Arc endpoint: ({end_x:.3f}, {end_y:.3f})")
        print(f"[Step 4 - Sector Wire] Pending wires: {len(sector_wire.ctx.pendingWires)}")
        print(f"[Step 4 - Sector Wire] {'PASS' if len(sector_wire.ctx.pendingWires) > 0 else 'MISMATCH: no pending wires'}")
    
        # --- Step 5: Extrude the sector to create a wedge solid ---
        # Center the wedge vertically to match the cylinder (centered=True by default for cylinder)
        sector_solid = (
            cq.Workplane("XY", origin=(0, 0, -cut_height/2))
            .moveTo(0, 0)
            .lineTo(big_r, 0)
            .threePointArc((arc_mid_x, arc_mid_y), (end_x, end_y))
            .close()
            .extrude(cut_height)
        )
    
        # --- Debug: Step 5 ---
        bb5 = sector_solid.val().BoundingBox()
        vol5 = sector_solid.val().Volume()
        # Approximate sector area = (angle/2pi) * pi*r^2 = angle*r^2/2
        approx_sector_area = 0.5 * cut_angle_rad * big_r**2
        approx_sector_vol = approx_sector_area * cut_height
        print(f"[Step 5 - Sector Solid] BoundingBox: x={bb5.xlen:.2f}, y={bb5.ylen:.2f}, z={bb5.zlen:.2f}")
        print(f"[Step 5 - Sector Solid] Volume: {vol5:.4f}, Approx expected: {approx_sector_vol:.4f}")
        print(f"[Step 5 - Sector Solid] zmin={bb5.zmin:.2f}, zmax={bb5.zmax:.2f}")
        print(f"[Step 5 - Sector Solid] {'PASS' if abs(bb5.zlen - cut_height) < 0.1 else 'MISMATCH: height wrong'}")
    
        # --- Step 6: Cut the sector wedge from the hollow cylinder ---
        result = hollow.cut(sector_solid)
    
        # --- Debug: Step 6 ---
        bb6 = result.val().BoundingBox()
        vol6 = result.val().Volume()
        # Expected volume: hollow cylinder minus the sector portion of the annulus
        # Sector fraction = cut_angle_deg / 360
        sector_fraction = cut_angle_deg / 360.0
        annulus_vol = math.pi * (outer_r**2 - inner_r**2) * height
        expected_vol6 = annulus_vol * (1.0 - sector_fraction)
        print(f"[Step 6 - Final Pipe] BoundingBox: x={bb6.xlen:.2f}, y={bb6.ylen:.2f}, z={bb6.zlen:.2f}")
        print(f"[Step 6 - Final Pipe] Volume: {vol6:.4f}")
        print(f"[Step 6 - Final Pipe] Expected volume (approx): {expected_vol6:.4f}")
        print(f"[Step 6 - Final Pipe] Total faces: {result.faces().size()}")
        print(f"[Step 6 - Final Pipe] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 6 - Final Pipe] Planar faces: {result.faces('%Plane').size()}")
        vol_ratio = abs(vol6 - expected_vol6) / expected_vol6
        print(f"[Step 6 - Final Pipe] Volume ratio error: {vol_ratio:.4f}")
        print(f"[Step 6 - Final Pipe] {'PASS' if vol_ratio < 0.02 else 'MISMATCH: volume off'}")
    
        # --- Final object verification ---
        TOL = 0.5   # mm tolerance for bounding box
        VOL_TOL = 0.02  # 2% volume tolerance
    
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box: after removing a 90° sector from 0° to 90°,
        # the shape spans from -outer_r to +outer_r in X (the 270° arc still reaches -X),
        # and from -outer_r to +outer_r in Y (the 270° arc still reaches -Y),
        # but the cut removes the +X/+Y quadrant.
        # Actually: the remaining arc goes from 90° to 360° (i.e., 90° to 0° going the long way).
        # So in X: from -outer_r to +outer_r (the arc passes through 180° and 270°, reaching -X and -Y)
        # In Y: from -outer_r to the inner wall at 90° boundary (y=0 at 0° boundary, y=inner_r at 90° cut face)
        # Let's just check height and that it's smaller than full hollow cylinder
        assert abs(bb_f.zlen - height) < TOL, \
            f"Height: expected {height}, got {bb_f.zlen:.3f}"
    
        assert abs(bb_f.xlen - 2*outer_r) < TOL, \
            f"X span: expected {2*outer_r}, got {bb_f.xlen:.3f}"
    
        # Volume check: should be 75% of the hollow cylinder (270/360)
        assert abs(vol_f - expected_vol6) / expected_vol6 < VOL_TOL, \
            f"Volume: expected ~{expected_vol6:.2f}, got {vol_f:.2f}"
    
        # Should have cylindrical faces (inner arc + outer arc = 2 cylindrical faces)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, \
            f"Cylindrical faces: expected >= 2, got {cyl_face_count}"
    
        # Should have planar faces (top, bottom, and 2 cut faces = at least 4)
        plane_face_count = result.faces("%Plane").size()
        assert plane_face_count >= 4, \
            f"Planar faces: expected >= 4, got {plane_face_count}"
    
        # The shape should be a single solid
        solid_count = result.solids().size()
        assert solid_count == 1, \
            f"Solid count: expected 1, got {solid_count}"
    
        # Center of mass should be roughly at z=0 (symmetric about XY plane)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.z) < TOL, \
            f"Center of mass Z: expected ~0, got {com.z:.3f}"
    
        # The interior of the pipe wall should be hollow (point inside wall should be inside shape)
        # A point at radius midpoint (17mm), at 180° (opposite the cut), at z=0
        mid_r = (outer_r + inner_r) / 2.0
        test_point = (-mid_r, 0, 0)   # 180° — well within the remaining 270° arc
        assert result.val().isInside(test_point), \
            f"Point {test_point} should be inside the pipe wall"
    
        # A point in the cut sector should NOT be inside the shape
        # At 45° (middle of the cut sector), at mid radius
        cut_test_x = mid_r * math.cos(math.radians(45))
        cut_test_y = mid_r * math.sin(math.radians(45))
        cut_test_point = (cut_test_x, cut_test_y, 0)
        assert not result.val().isInside(cut_test_point), \
            f"Point {cut_test_point} should be OUTSIDE (in cut sector)"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00995686/gpt_generated.stl')
