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
        length = 1.5
        width  = 0.017559   # thin dimension (Y)
        height = 0.546823   # Z dimension
        hole_d = 0.301003
        hole_r = hole_d / 2.0  # 0.1505015
    
        # Hole positioning
        dist_from_left = 0.446488   # from left edge along X
        dist_from_top  = 0.050167   # from top edge along Z
        hole_spacing   = hole_d + 0.050167  # 0.351170 along X
    
        # Box is centered at origin
        x_left  = -length / 2.0   # -0.75
        z_top   =  height / 2.0   # +0.2734115
    
        # Hole centers
        hole_x1 = x_left + dist_from_left                  # -0.303512
        hole_x2 = hole_x1 + hole_spacing                   #  0.047658
        hole_x3 = hole_x2 + hole_spacing                   #  0.398828
        hole_z  = z_top - dist_from_top                    #  0.223244
    
        print(f"[Params] length={length}, width={width}, height={height}")
        print(f"[Params] hole_d={hole_d}, hole_r={hole_r}")
        print(f"[Params] x_left={x_left}, z_top={z_top}")
        print(f"[Params] hole_x1={hole_x1:.6f}, hole_x2={hole_x2:.6f}, hole_x3={hole_x3:.6f}")
        print(f"[Params] hole_z={hole_z:.6f}")
        print(f"[Params] hole top z = {hole_z + hole_r:.6f}, plate top z = {z_top:.6f}")
        print(f"[Params] Holes extend beyond plate top: {hole_z + hole_r > z_top}")
    
        # --- Step 1: Create base rectangular plate ---
        # Box: length along X, width along Y (thin), height along Z
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol_step1 = result.val().Volume()
        expected_vol = length * width * height
        print(f"\n[Step 1 - Base plate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected:    x={length}, y={width}, z={height}")
        print(f"[Step 1 - Base plate] Volume: {vol_step1:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        x_ok = abs(bb.xlen - length) < 0.001
        y_ok = abs(bb.ylen - width)  < 0.001
        z_ok = abs(bb.zlen - height) < 0.001
        print(f"[Step 1 - Base plate] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut three circular holes through the Y (width) dimension ---
        # Holes are drilled through the thin Y dimension
        # Use the +Y face as workplane: local x = global X, local y = global Z
        result = (
            result
            .faces("+Y").workplane()
            .pushPoints([
                (hole_x1, hole_z),
                (hole_x2, hole_z),
                (hole_x3, hole_z),
            ])
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol_step2 = result.val().Volume()
        solid_vol = length * width * height
        # Note: holes are partially clipped by plate top edge since hole_z + hole_r > z_top
        # Full cylinder volume per hole (if not clipped):
        hole_vol_full = math.pi * hole_r**2 * width
        # Upper bound: solid volume (no holes removed)
        # Lower bound: solid - 3 full cylinders
        expected_vol_lower = solid_vol - 3 * hole_vol_full
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Holes] Volume: {vol_step2:.8f}")
        print(f"[Step 2 - Holes] Solid volume (no holes): {solid_vol:.8f}")
        print(f"[Step 2 - Holes] Lower bound (3 full cylinders removed): {expected_vol_lower:.8f}")
        print(f"[Step 2 - Holes] Volume removed: {solid_vol - vol_step2:.8f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 3)")
        print(f"[Step 2 - Holes] Total faces: {result.faces().size()}")
        vol_in_range = expected_vol_lower <= vol_step2 <= solid_vol
        print(f"[Step 2 - Holes] Volume in valid range: {'PASS' if vol_in_range else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Cyl faces: {'PASS' if cyl_faces == 3 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Step 3: Rotate 180 degrees around Z-axis ---
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol_step3 = result.val().Volume()
        print(f"\n[Step 3 - Rotate 180° Z] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Rotate 180° Z] Volume: {vol_step3:.8f} (should be same as before rotation)")
        print(f"[Step 3 - Rotate 180° Z] Cylindrical faces: {result.faces('%Cylinder').size()}")
        vol_match = abs(vol_step3 - vol_step2) < 1e-6
        print(f"[Step 3 - Rotate 180° Z] {'PASS' if vol_match else 'MISMATCH: volume changed after rotation'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box should still match original plate dimensions
        # (rotation 180° around Z preserves XY extents)
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # Volume check: plate minus 3 holes (holes may be partially clipped at top edge)
        # The actual volume must be:
        #   - Less than the solid plate (holes removed something)
        #   - Greater than solid minus 3 full cylinders (holes are clipped, so less removed)
        actual_vol = result.val().Volume()
        solid_vol = length * width * height
        hole_vol_full_each = math.pi * hole_r**2 * width
        vol_lower_bound = solid_vol - 3 * hole_vol_full_each
        assert actual_vol < solid_vol, \
            f"Volume should be less than solid: solid={solid_vol:.8f}, actual={actual_vol:.8f}"
        assert actual_vol > vol_lower_bound, \
            f"Volume should be > solid - 3 full cylinders: lower={vol_lower_bound:.8f}, actual={actual_vol:.8f}"
    
        # Should have exactly 3 cylindrical faces (one per hole)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 3, \
            f"Cylindrical faces: expected 3, got {cyl_count}"
    
        # Planar faces: at least 6 (2 large flat faces + 4 sides)
        planar_count = result.faces("%Plane").size()
        print(f"[Final] Planar faces: {planar_count}")
        assert planar_count >= 6, \
            f"Planar faces: expected at least 6, got {planar_count}"
    
        # Center of mass Y should be near 0 (symmetric in Y)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        assert abs(com.y) < TOL, \
            f"Center of mass Y: expected ~0, got {com.y}"
    
        # Verify the volume is consistent with what was computed at step 2
        assert abs(actual_vol - vol_step2) < 1e-6, \
            f"Volume after rotation should equal volume before rotation: {vol_step2:.8f} vs {actual_vol:.8f}"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00984033/gpt_generated.stl')
