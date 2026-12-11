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
        base_len = 0.5      # X
        base_wid = 0.75     # Y
        base_h   = 0.15     # Z
        upper_len = 0.5     # X
        upper_wid = 0.35    # Y
        upper_h   = 0.15    # Z
        hole_dia  = 0.2     # diameter
        hole_r    = hole_dia / 2.0
    
        # Upper block is flush with +Y end of base
        # Base Y: 0 to 0.75 (centered=False)
        # Upper block Y: (0.75 - 0.35) to 0.75 = 0.40 to 0.75
        upper_y_start  = base_wid - upper_wid   # 0.40
        upper_y_end    = base_wid               # 0.75
        upper_y_center = (upper_y_start + upper_y_end) / 2.0  # 0.575
        upper_x_center = upper_len / 2.0        # 0.25
        upper_z_bottom = base_h                 # 0.15
        upper_z_top    = base_h + upper_h       # 0.30
        upper_z_center = (upper_z_bottom + upper_z_top) / 2.0  # 0.225
    
        total_h = base_h + upper_h  # 0.30
    
        # --- Step 1: Base block (0.5 x 0.75 x 0.15), centered=False ---
        base = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=False)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = base_len * base_wid * base_h
        print(f"[Step 1 - Base block] BoundingBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - Base block] Expected: {base_len} x {base_wid} x {base_h}")
        print(f"[Step 1 - Base block] Volume: {vol1:.6f} (expected: {expected_vol1:.6f})")
        print(f"[Step 1 - Base block] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb1.xlen - base_len) < 0.001 and abs(bb1.ylen - base_wid) < 0.001 and abs(bb1.zlen - base_h) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Upper block (0.5 x 0.35 x 0.15) on top of base, flush with +Y end ---
        upper = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(upper_x_center, upper_y_center, upper_z_center))
            .box(upper_len, upper_wid, upper_h)
        )
        result = base.union(upper)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = base_len * base_wid * base_h + upper_len * upper_wid * upper_h
        print(f"[Step 2 - Upper block] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Upper block] Expected bbox: {base_len} x {base_wid} x {total_h}")
        print(f"[Step 2 - Upper block] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Upper block] Faces: {result.faces().size()}")
        print(f"[Step 2 - Upper block] {'PASS' if abs(vol2 - expected_vol2) < 0.001 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Circular hole through center of upper block, passing through both blocks ---
        # Hole center in world coords: X=0.25, Y=0.575
        # Build cylinder from Z=0 upward through total_h=0.30, then cut from result
        hole_cyl = (
            cq.Workplane(
                cq.Plane(
                    origin=(upper_x_center, upper_y_center, 0.0),
                    xDir=(1, 0, 0),
                    normal=(0, 0, 1)
                )
            )
            .circle(hole_r)
            .extrude(total_h)
        )
    
        # --- Debug: hole cylinder ---
        bb_cyl = hole_cyl.val().BoundingBox()
        print(f"[Step 3 - Hole cyl] BoundingBox: x={bb_cyl.xlen:.4f}, y={bb_cyl.ylen:.4f}, z={bb_cyl.zlen:.4f}")
        print(f"[Step 3 - Hole cyl] Expected: {hole_dia} x {hole_dia} x {total_h}")
        print(f"[Step 3 - Hole cyl] Volume: {hole_cyl.val().Volume():.6f} (expected: {math.pi * hole_r**2 * total_h:.6f})")
        print(f"[Step 3 - Hole cyl] {'PASS' if abs(bb_cyl.zlen - total_h) < 0.001 else 'MISMATCH: cylinder height wrong'}")
    
        result = result.cut(hole_cyl)
    
        # --- Debug: Step 3 after cut ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        hole_vol = math.pi * hole_r ** 2 * total_h
        expected_vol3 = expected_vol2 - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Hole] Volume: {vol3:.6f} (expected: ~{expected_vol3:.6f})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: >= 1)")
        print(f"[Step 3 - Hole] Volume diff: {abs(vol3 - expected_vol3):.6f}")
        print(f"[Step 3 - Hole] {'PASS' if abs(vol3 - expected_vol3) < 0.001 and cyl_faces >= 1 else 'MISMATCH'}")
    
        # --- Step 4: Center the entire model at the origin ---
        bb4 = result.val().BoundingBox()
        cx = (bb4.xmin + bb4.xmax) / 2.0
        cy = (bb4.ymin + bb4.ymax) / 2.0
        cz = (bb4.zmin + bb4.zmax) / 2.0
        print(f"[Step 4 - Pre-center] BBox center: ({cx:.4f}, {cy:.4f}, {cz:.4f})")
        result = result.translate((-cx, -cy, -cz))
    
        # --- Debug: Step 4 ---
        bb5 = result.val().BoundingBox()
        center = result.val().CenterOfBoundBox()
        print(f"[Step 4 - Centered] BoundingBox: x={bb5.xlen:.4f}, y={bb5.ylen:.4f}, z={bb5.zlen:.4f}")
        print(f"[Step 4 - Centered] BBox center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        print(f"[Step 4 - Centered] Expected center: (0, 0, 0)")
        print(f"[Step 4 - Centered] {'PASS' if abs(center.x) < 0.001 and abs(center.y) < 0.001 and abs(center.z) < 0.001 else 'MISMATCH: center not at origin'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb_final = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb_final.xlen - base_len) < TOL, \
            f"X dimension: expected {base_len}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - base_wid) < TOL, \
            f"Y dimension: expected {base_wid}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - total_h) < TOL, \
            f"Z dimension: expected {total_h}, got {bb_final.zlen:.4f}"
    
        # Bounding box center at origin
        center_final = result.val().CenterOfBoundBox()
        assert abs(center_final.x) < TOL, \
            f"Center X: expected 0, got {center_final.x:.4f}"
        assert abs(center_final.y) < TOL, \
            f"Center Y: expected 0, got {center_final.y:.4f}"
        assert abs(center_final.z) < TOL, \
            f"Center Z: expected 0, got {center_final.z:.4f}"
    
        # Volume check (with hole)
        vol_final = result.val().Volume()
        solid_vol = base_len * base_wid * base_h + upper_len * upper_wid * upper_h
        hole_vol_final = math.pi * hole_r ** 2 * total_h
        expected_vol_final = solid_vol - hole_vol_final
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Cylindrical face (hole)
        assert result.faces("%Cylinder").size() >= 1, \
            f"Expected at least 1 cylindrical face (hole), got {result.faces('%Cylinder').size()}"
    
        # After centering: cx=0.25, cy=0.375, cz=0.15
        # Hole world coords before centering: X=0.25, Y=0.575
        # After centering: X=0.0, Y=0.2
        hole_x_final = upper_x_center - cx   # 0.0
        hole_y_final = upper_y_center - cy   # 0.2
    
        # Check points along hole axis are NOT inside solid (hole is empty)
        # Test at bottom of base (Z = -0.15 + small offset)
        pt_bottom = (hole_x_final, hole_y_final, -total_h/2.0 + 0.01)
        assert not result.val().isInside(pt_bottom, tolerance=0.001), \
            f"Point at hole bottom {pt_bottom} should be empty (hole), but isInside=True"
    
        # Test at mid-height of base
        pt_base_mid = (hole_x_final, hole_y_final, -total_h/4.0)
        assert not result.val().isInside(pt_base_mid, tolerance=0.001), \
            f"Point at hole mid-base {pt_base_mid} should be empty (hole), but isInside=True"
    
        # Test at mid-height of upper block
        pt_upper_mid = (hole_x_final, hole_y_final, total_h/4.0)
        assert not result.val().isInside(pt_upper_mid, tolerance=0.001), \
            f"Point at hole mid-upper {pt_upper_mid} should be empty (hole), but isInside=True"
    
        # Verify solid material exists away from hole in base region
        # Point near corner of base, away from hole
        pt_base_solid = (
            -base_len/2.0 + 0.05,   # near left edge X
            -base_wid/2.0 + 0.05,   # near front edge Y (far from hole at Y=0.2)
            -total_h/2.0 + 0.05     # near bottom of base
        )
        assert result.val().isInside(pt_base_solid, tolerance=0.001), \
            f"Point in base solid {pt_base_solid} should be inside solid, but isInside=False"
    
        # Verify solid material exists in upper block away from hole
        # Upper block after centering: Y from (0.40-0.375)=0.025 to (0.75-0.375)=0.375
        # Upper block Z: from (0.15-0.15)=0.0 to (0.30-0.15)=0.15
        # Point in upper block corner, away from hole center (X=0, Y=0.2)
        pt_upper_solid = (
            -upper_len/2.0 + 0.05,  # near left edge X
             0.30,                   # near +Y edge of upper block (0.375), far from hole
             total_h/2.0 - 0.02     # near top of upper block
        )
        assert result.val().isInside(pt_upper_solid, tolerance=0.001), \
            f"Point in upper block solid {pt_upper_solid} should be inside solid, but isInside=False"
    
        # Verify point in base region where upper block does NOT exist is solid (base only area)
        # Base-only region: Y from -0.375 to 0.025 (before upper block starts)
        pt_base_only = (
            0.0,                     # center X
            -base_wid/2.0 + 0.05,   # Y near front of base, no upper block here
            -total_h/2.0 + 0.05     # near bottom of base
        )
        assert result.val().isInside(pt_base_only, tolerance=0.001), \
            f"Point in base-only region {pt_base_only} should be inside solid, but isInside=False"
    
        # Verify point above upper block is NOT inside solid
        pt_above = (0.0, 0.2, total_h/2.0 + 0.05)
        assert not result.val().isInside(pt_above, tolerance=0.001), \
            f"Point above model {pt_above} should be outside solid, but isInside=True"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998843/gpt_generated.stl')
