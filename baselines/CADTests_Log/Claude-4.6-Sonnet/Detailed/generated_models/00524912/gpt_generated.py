import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Larger rectangle (door panel) - in XY plane
        door_len = 0.416808   # X direction
        door_wid = 0.033235   # Y direction
        door_h   = 0.75       # Z direction (extrusion height)
    
        # Smaller rectangle (hinge) - in YZ plane (rotated 90° around Z)
        hinge_len = 0.211685  # runs along Y after rotation
        hinge_wid = 0.065736  # runs along X after rotation
        hinge_h   = 0.411987  # Z direction (extrusion height)
        padding   = 0.0065309 # Z offset from base of larger rectangle
    
        # --- Step 1: Create the larger rectangle (door panel) ---
        # Centered at origin in XY plane, extruded in +Z (base at Z=0)
        door = cq.Workplane("XY").box(door_len, door_wid, door_h, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        door_solid = door.val()
        bb = door_solid.BoundingBox()
        print(f"[Step 1 - Door] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Door] Expected: {door_len:.6f} x {door_wid:.6f} x {door_h:.6f}")
        print(f"[Step 1 - Door] xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"[Step 1 - Door] ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"[Step 1 - Door] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        vol_door = door_len * door_wid * door_h
        print(f"[Step 1 - Door] Volume: {door_solid.Volume():.6f} (expected: {vol_door:.6f})")
        face_count_door = len(door_solid.Faces())
        print(f"[Step 1 - Door] Faces (on solid): {face_count_door} (expected: 6)")
        ok = (abs(bb.xlen - door_len) < 0.001 and abs(bb.ylen - door_wid) < 0.001 and abs(bb.zlen - door_h) < 0.001)
        print(f"[Step 1 - Door] {'PASS' if ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the smaller rectangle (hinge) ---
        # The hinge is in YZ plane: length (0.211685) along Y, width (0.065736) along X
        # Centered in Y at 0, width in X
        # Z: starts at padding, height = hinge_h
        # Connection: hinge's -X face aligns with door's +X face
        # Door X range: -door_len/2 to +door_len/2
        # Hinge center X = door_len/2 + hinge_wid/2
    
        hinge_x_center = door_len/2 + hinge_wid/2
        hinge_y_center = 0.0  # centered at same Y as door
        hinge_z_start  = padding  # Z offset from base
    
        # Create hinge: box with width along X, length along Y, height along Z
        hinge = (cq.Workplane("XY")
                 .box(hinge_wid, hinge_len, hinge_h, centered=(True, True, False))
                 .translate((hinge_x_center, hinge_y_center, hinge_z_start)))
    
        # --- Debug: Step 2 ---
        hinge_solid = hinge.val()
        bb2 = hinge_solid.BoundingBox()
        print(f"\n[Step 2 - Hinge] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hinge] Expected: {hinge_wid:.6f} x {hinge_len:.6f} x {hinge_h:.6f}")
        print(f"[Step 2 - Hinge] xmin={bb2.xmin:.6f}, xmax={bb2.xmax:.6f}")
        print(f"[Step 2 - Hinge] ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f}")
        print(f"[Step 2 - Hinge] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        vol_hinge = hinge_wid * hinge_len * hinge_h
        print(f"[Step 2 - Hinge] Volume: {hinge_solid.Volume():.6f} (expected: {vol_hinge:.6f})")
        face_count_hinge = len(hinge_solid.Faces())
        print(f"[Step 2 - Hinge] Faces (on solid): {face_count_hinge} (expected: 6)")
        door_xmax = door_len/2
        print(f"[Step 2 - Hinge] hinge xmin={bb2.xmin:.6f}, door xmax={door_xmax:.6f}")
        ok2 = (abs(bb2.xlen - hinge_wid) < 0.001 and abs(bb2.ylen - hinge_len) < 0.001 and abs(bb2.zlen - hinge_h) < 0.001)
        print(f"[Step 2 - Hinge] Dims: {'PASS' if ok2 else 'MISMATCH: dimensions wrong'}")
        conn_ok = abs(bb2.xmin - door_xmax) < 0.001
        print(f"[Step 2 - Hinge] Connection at edge: {'PASS' if conn_ok else 'MISMATCH'}")
        pad_ok = abs(bb2.zmin - padding) < 0.001
        print(f"[Step 2 - Hinge] Padding from base: {'PASS' if pad_ok else 'MISMATCH'}")
    
        # --- Step 3: Combine into a compound ---
        result = door.add(hinge)
    
        # --- Debug: Step 3 ---
        n_solids = result.solids().size()
        print(f"\n[Step 3 - Combined] Solids on stack: {n_solids}")
        # Get bounding box of each solid individually
        solid_vals = result.solids().vals()
        for i, s in enumerate(solid_vals):
            sbb = s.BoundingBox()
            print(f"[Step 3 - Combined] Solid {i}: x={sbb.xlen:.6f}, y={sbb.ylen:.6f}, z={sbb.zlen:.6f}, vol={s.Volume():.6f}, faces={len(s.Faces())}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Get individual solid shapes for verification
        solid_list = result.solids().vals()
        print(f"\n[Final] Number of solids: {len(solid_list)}")
    
        # Sort solids by volume descending: door (larger) first, hinge (smaller) second
        solid_list_sorted = sorted(solid_list, key=lambda s: s.Volume(), reverse=True)
        door_s  = solid_list_sorted[0]
        hinge_s = solid_list_sorted[1]
    
        door_bb  = door_s.BoundingBox()
        hinge_bb = hinge_s.BoundingBox()
    
        print(f"[Final] Door solid  BB: x={door_bb.xlen:.6f}, y={door_bb.ylen:.6f}, z={door_bb.zlen:.6f}")
        print(f"[Final] Hinge solid BB: x={hinge_bb.xlen:.6f}, y={hinge_bb.ylen:.6f}, z={hinge_bb.zlen:.6f}")
    
        # Verify door dimensions
        assert abs(door_bb.xlen - door_len) < TOL, f"Door X: expected {door_len}, got {door_bb.xlen}"
        assert abs(door_bb.ylen - door_wid) < TOL, f"Door Y: expected {door_wid}, got {door_bb.ylen}"
        assert abs(door_bb.zlen - door_h)   < TOL, f"Door Z: expected {door_h}, got {door_bb.zlen}"
        assert abs(door_bb.zmin - 0.0)      < TOL, f"Door Z base: expected 0.0, got {door_bb.zmin}"
        assert abs(door_bb.zmax - door_h)   < TOL, f"Door Z top: expected {door_h}, got {door_bb.zmax}"
    
        # Verify door volume
        expected_door_vol = door_len * door_wid * door_h
        assert abs(door_s.Volume() - expected_door_vol) / expected_door_vol < 0.01, \
            f"Door volume: expected {expected_door_vol:.6f}, got {door_s.Volume():.6f}"
    
        # Verify door face count (on the solid shape directly)
        door_face_count = len(door_s.Faces())
        assert door_face_count == 6, f"Door faces: expected 6, got {door_face_count}"
    
        # Verify hinge dimensions
        assert abs(hinge_bb.xlen - hinge_wid) < TOL, f"Hinge X: expected {hinge_wid}, got {hinge_bb.xlen}"
        assert abs(hinge_bb.ylen - hinge_len) < TOL, f"Hinge Y: expected {hinge_len}, got {hinge_bb.ylen}"
        assert abs(hinge_bb.zlen - hinge_h)   < TOL, f"Hinge Z: expected {hinge_h}, got {hinge_bb.zlen}"
    
        # Verify hinge volume
        expected_hinge_vol = hinge_wid * hinge_len * hinge_h
        assert abs(hinge_s.Volume() - expected_hinge_vol) / expected_hinge_vol < 0.01, \
            f"Hinge volume: expected {expected_hinge_vol:.6f}, got {hinge_s.Volume():.6f}"
    
        # Verify hinge face count (on the solid shape directly)
        hinge_face_count = len(hinge_s.Faces())
        assert hinge_face_count == 6, f"Hinge faces: expected 6, got {hinge_face_count}"
    
        # Verify hinge Z padding from base
        assert abs(hinge_bb.zmin - padding) < TOL, \
            f"Hinge Z padding: expected {padding}, got {hinge_bb.zmin}"
    
        # Verify connection: hinge xmin == door xmax (connected at one edge)
        assert abs(hinge_bb.xmin - door_bb.xmax) < TOL, \
            f"Connection: hinge xmin ({hinge_bb.xmin:.6f}) != door xmax ({door_bb.xmax:.6f})"
    
        # Verify hinge is centered in Y (same center as door)
        hinge_y_center_actual = (hinge_bb.ymin + hinge_bb.ymax) / 2
        door_y_center_actual  = (door_bb.ymin + door_bb.ymax) / 2
        assert abs(hinge_y_center_actual - door_y_center_actual) < TOL, \
            f"Y centers: hinge={hinge_y_center_actual:.6f}, door={door_y_center_actual:.6f}"
    
        # Verify hinge length ≈ half door length
        ratio_len = hinge_len / door_len
        print(f"[Final] hinge_len/door_len = {ratio_len:.4f} (expected ~0.5)")
        assert 0.45 < ratio_len < 0.55, \
            f"Hinge length / door length ratio: expected ~0.5, got {ratio_len:.4f}"
    
        # Verify two separate solids in compound
        assert len(solid_list) == 2, f"Combined solids: expected 2, got {len(solid_list)}"
    
        print("\n[Final Verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00524912/gpt_generated.stl')
