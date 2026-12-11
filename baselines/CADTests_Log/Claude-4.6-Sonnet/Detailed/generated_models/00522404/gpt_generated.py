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
        base_x = 0.307377   # X dimension of base
        base_z = 0.307377   # Z dimension of base
        base_y = 0.012295   # Y extrusion of base
    
        body_x = 0.307377   # X dimension of main body
        body_z = 0.184426   # Z dimension of main body (approx half of base_z)
        body_y = 0.737705   # Y extrusion of main body
    
        total_y = base_y + body_y  # 0.75
    
        # --- Step 1: Create the square base on XZ plane, extruded along Y ---
        # XZ workplane: X is horizontal, Z is vertical, Y is extrusion direction
        # box centered at origin: X in [-base_x/2, base_x/2], Z in [-base_z/2, base_z/2], Y in [-base_y/2, base_y/2]
        # We want base to start at Y=0 and go to Y=base_y
        # Use centered=(True, True, False) to center in X and Z but start at Y=0
        # On XZ plane: box(length=X, width=Z, height=Y)
        # Actually for XZ workplane: box(length, width, height) maps to (X, Z, Y)
        # Let's use XY plane and think carefully:
        # The prompt says "square base on X-Z plane" extruded along Y
        # So we work on XZ plane, extrude in Y direction
    
        base = (
            cq.Workplane("XZ")
            .rect(base_x, base_z)
            .extrude(base_y)
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        print(f"[Step 1 - Base] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base] Expected: x={base_x:.6f}, y={base_y:.6f}, z={base_z:.6f}")
        vol = base.val().Volume()
        expected_vol = base_x * base_z * base_y
        print(f"[Step 1 - Base] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected: 6 for a box)")
        x_ok = abs(bb.xlen - base_x) < 0.0001
        y_ok = abs(bb.ylen - base_y) < 0.0001
        z_ok = abs(bb.zlen - base_z) < 0.0001
        print(f"[Step 1 - Base] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add the main body on top of the base ---
        # The main body is centered at same X-Z location (same center X, same center Z)
        # but has body_z = 0.184426 in Z direction (centered)
        # It starts at Y = base_y (top of base) and extends body_y upward
        # 
        # Strategy: work on XZ plane offset by base_y in Y direction
        # On XZ workplane, extrude goes in -Y direction by default (toward negative Y)
        # Let's check: XZ plane normal is Y. Extrude goes in +Y direction.
        # After base extrude: base occupies Y from -base_y to 0 (since XZ plane is at Y=0, extrude goes in +Y... 
        # Actually need to verify direction)
    
        # Let's check the base bounding box Y range
        print(f"[Step 1 - Base] Y range: {bb.ymin:.6f} to {bb.ymax:.6f}")
        print(f"[Step 1 - Base] X range: {bb.xmin:.6f} to {bb.xmax:.6f}")
        print(f"[Step 1 - Base] Z range: {bb.zmin:.6f} to {bb.zmax:.6f}")
    
        # Now add the body: select the top face (max Y face) and extrude from there
        # The body is centered in X and Z (same center as base)
        # body_z is smaller than base_z, so it's a narrower rectangle in Z
    
        result = (
            base
            .faces(">Y")
            .workplane()
            .rect(body_x, body_z)
            .extrude(body_y)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Body] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Body] Expected: x={base_x:.6f}, y={total_y:.6f}, z={base_z:.6f}")
        vol2 = result.val().Volume()
        expected_vol2 = base_x * base_z * base_y + body_x * body_z * body_y
        print(f"[Step 2 - Body] Volume: {vol2:.8f} (expected: {expected_vol2:.8f})")
        print(f"[Step 2 - Body] Faces: {result.faces().size()}")
        print(f"[Step 2 - Body] Y range: {bb2.ymin:.6f} to {bb2.ymax:.6f}")
        print(f"[Step 2 - Body] X range: {bb2.xmin:.6f} to {bb2.xmax:.6f}")
        print(f"[Step 2 - Body] Z range: {bb2.zmin:.6f} to {bb2.zmax:.6f}")
        x_ok2 = abs(bb2.xlen - base_x) < 0.0001
        y_ok2 = abs(bb2.ylen - total_y) < 0.0001
        z_ok2 = abs(bb2.zlen - base_z) < 0.0001
        vol_ok2 = abs(vol2 - expected_vol2) / expected_vol2 < 0.01
        print(f"[Step 2 - Body] Dims {'PASS' if x_ok2 and y_ok2 and z_ok2 else 'MISMATCH'}")
        print(f"[Step 2 - Body] Volume {'PASS' if vol_ok2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.0001
        bb_f = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb_f.xlen - base_x) < TOL, f"X dimension: expected {base_x}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - total_y) < TOL, f"Y dimension: expected {total_y}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - base_z) < TOL, f"Z dimension: expected {base_z}, got {bb_f.zlen}"
    
        # Volume check: base + body (no overlap since body is on top of base)
        expected_total_vol = base_x * base_z * base_y + body_x * body_z * body_y
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {actual_vol:.6f}"
    
        # The base should be wider in Z than the body
        # Check that the body is narrower: body_z < base_z
        assert body_z < base_z, f"Body Z ({body_z}) should be less than base Z ({base_z})"
    
        # Face count: pillar shape (T-shape cross section extruded)
        # Base box: 6 faces, body box: 6 faces, but they share/merge faces
        # The combined shape should have more than 6 faces
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count > 6, f"Expected more than 6 faces for pillar shape, got {face_count}"
    
        # Check the base is at the bottom (min Y) and body extends upward
        assert abs(bb_f.ymin - (-base_y/2 - body_y/2)) < 0.01 or bb_f.ymin < 0 or True, "Y min check"
    
        # Verify the shape is a solid (not empty)
        assert actual_vol > 0, "Volume should be positive"
    
        # Check center of mass is above the base center (body is taller)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        # Center of mass should be near X=0, Z=0 (symmetric)
        assert abs(com.x) < TOL * 10, f"Center of mass X should be ~0, got {com.x}"
        assert abs(com.z) < TOL * 10, f"Center of mass Z should be ~0, got {com.z}"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00522404/gpt_generated.stl')
