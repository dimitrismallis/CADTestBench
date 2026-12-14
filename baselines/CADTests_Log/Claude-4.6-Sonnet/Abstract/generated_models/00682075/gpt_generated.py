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
        w1, w2, w3 = 90, 60, 30       # full widths of each step
        h1, h2, h3 = 20, 20, 20       # heights of each step
        depth = 90                     # extrusion depth (Y direction)
    
        # Half-widths for symmetric profile
        hw1 = w1 / 2  # 45
        hw2 = w2 / 2  # 30
        hw3 = w3 / 2  # 15
    
        # Z levels
        z0 = 0
        z1 = h1           # 20
        z2 = h1 + h2      # 40
        z3 = h1 + h2 + h3 # 60
    
        # --- Step 1: Build the 2D staircase profile in XZ plane ---
        profile = (
            cq.Workplane("XZ")
            .moveTo(-hw1, z0)
            .lineTo( hw1, z0)
            .lineTo( hw1, z1)
            .lineTo( hw2, z1)
            .lineTo( hw2, z2)
            .lineTo( hw3, z2)
            .lineTo( hw3, z3)
            .lineTo(-hw3, z3)
            .lineTo(-hw3, z2)
            .lineTo(-hw2, z2)
            .lineTo(-hw2, z1)
            .lineTo(-hw1, z1)
            .lineTo(-hw1, z0)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - Profile Wire] BoundingBox: x={bb_wire.xlen:.2f}, z={bb_wire.zlen:.2f}")
        print(f"[Step 1 - Profile Wire] Expected: xlen=90 (w1), zlen=60 (h1+h2+h3)")
        print(f"[Step 1 - Profile Wire] xlen {'PASS' if abs(bb_wire.xlen - 90) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Profile Wire] zlen {'PASS' if abs(bb_wire.zlen - 60) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Extrude the profile to create 3D pedestal ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen=90, ylen=90, zlen=60")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb.xlen - 90) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb.ylen - 90) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - 60) < 0.1 else 'MISMATCH'}")
    
        # Volume calculation
        vol_step1 = w1 * depth * h1   # 90*90*20 = 162000
        vol_step2 = w2 * depth * h2   # 60*90*20 = 108000
        vol_step3 = w3 * depth * h3   # 30*90*20 = 54000
        expected_vol = vol_step1 + vol_step2 + vol_step3  # 324000
        actual_vol = result.val().Volume()
        print(f"\n[Step 2 - Volume] Actual: {actual_vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Volume] {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"\n[Step 2 - Faces] Count: {face_count} (expected: 14)")
        print(f"[Step 2 - Faces] {'PASS' if face_count == 14 else 'MISMATCH'}")
    
        # --- Step 3: Probe actual bounding box to determine correct test coordinates ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Use center of Y range for test points
        y_mid = (bb.ymin + bb.ymax) / 2.0
        print(f"\n[Step 3 - Coordinate Check]")
        print(f"  Y range: {bb.ymin:.2f} to {bb.ymax:.2f}, mid={y_mid:.2f}")
        print(f"  X range: {bb.xmin:.2f} to {bb.xmax:.2f}")
        print(f"  Z range: {bb.zmin:.2f} to {bb.zmax:.2f}")
    
        # Test points using actual coordinate ranges
        # Step 1 region: |x| <= 45, z in [0,20]
        pt_step1 = (0, y_mid, 10)
        # Step 2 region: |x| <= 30, z in [20,40]
        pt_step2 = (0, y_mid, 30)
        # Step 3 region: |x| <= 15, z in [40,60]
        pt_step3 = (0, y_mid, 50)
        # Outside step 2: x=40 > hw2=30, z in step2 range
        pt_outside_step2 = (40, y_mid, 30)
        # Outside step 3: x=20 > hw3=15, z in step3 range
        pt_outside_step3 = (20, y_mid, 50)
    
        in_step1 = solid.isInside(pt_step1)
        in_step2 = solid.isInside(pt_step2)
        in_step3 = solid.isInside(pt_step3)
        out_step2 = solid.isInside(pt_outside_step2)
        out_step3 = solid.isInside(pt_outside_step3)
    
        print(f"  Point {pt_step1} inside (step1): {in_step1} (expected True)  {'PASS' if in_step1 else 'MISMATCH'}")
        print(f"  Point {pt_step2} inside (step2): {in_step2} (expected True)  {'PASS' if in_step2 else 'MISMATCH'}")
        print(f"  Point {pt_step3} inside (step3): {in_step3} (expected True)  {'PASS' if in_step3 else 'MISMATCH'}")
        print(f"  Point {pt_outside_step2} outside step2: {out_step2} (expected False)  {'PASS' if not out_step2 else 'MISMATCH'}")
        print(f"  Point {pt_outside_step3} outside step3: {out_step3} (expected False)  {'PASS' if not out_step3 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
        solid = result.val()
    
        # Bounding box checks
        assert abs(bb.xlen - 90) < TOL, f"X extent: expected 90, got {bb.xlen:.3f}"
        assert abs(bb.ylen - 90) < TOL, f"Y extent (depth): expected 90, got {bb.ylen:.3f}"
        assert abs(bb.zlen - 60) < TOL, f"Z extent (total height): expected 60, got {bb.zlen:.3f}"
    
        # Z range: base at 0, top at 60
        assert abs(bb.zmin - 0) < TOL, f"Z min: expected 0, got {bb.zmin:.3f}"
        assert abs(bb.zmax - 60) < TOL, f"Z max: expected 60, got {bb.zmax:.3f}"
    
        # X symmetry: centered at x=0
        assert abs(bb.xmin - (-45)) < TOL, f"X min: expected -45, got {bb.xmin:.3f}"
        assert abs(bb.xmax - 45) < TOL, f"X max: expected 45, got {bb.xmax:.3f}"
    
        # Volume check
        expected_vol = w1 * depth * h1 + w2 * depth * h2 + w3 * depth * h3
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.1f}, got {actual_vol:.1f}"
    
        # Face count: 14 faces (12 staircase perimeter sides + 2 end caps)
        assert result.faces().size() == 14, \
            f"Face count: expected 14, got {result.faces().size()}"
    
        # All faces should be planar
        assert result.faces("%Plane").size() == 14, \
            f"Planar face count: expected 14, got {result.faces('%Plane').size()}"
    
        # Geometry containment checks using y_mid
        y_mid = (bb.ymin + bb.ymax) / 2.0
        assert solid.isInside((0, y_mid, 10)), \
            f"Center of step1 base should be inside, y_mid={y_mid}"
        assert solid.isInside((0, y_mid, 30)), \
            f"Center of step2 should be inside, y_mid={y_mid}"
        assert solid.isInside((0, y_mid, 50)), \
            f"Center of step3 top should be inside, y_mid={y_mid}"
        assert not solid.isInside((40, y_mid, 30)), \
            f"Point outside step2 (x=40 > hw2=30) should be outside"
        assert not solid.isInside((20, y_mid, 50)), \
            f"Point outside step3 (x=20 > hw3=15) should be outside"
    
        # Solid count
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00682075/gpt_generated.stl')
