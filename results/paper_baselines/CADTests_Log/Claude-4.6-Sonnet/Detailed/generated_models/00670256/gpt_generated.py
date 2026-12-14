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
        outer_w = 0.1875
        outer_h = 0.1875
        extrusion = 0.75
        padding = 0.014063
        inner_w = outer_w - 2 * padding
        inner_h = outer_h - 2 * padding
    
        print(f"[Params] outer: {outer_w} x {outer_h}, extrusion: {extrusion}")
        print(f"[Params] padding: {padding}, inner: {inner_w:.6f} x {inner_h:.6f}")
    
        # --- Step 1: Create outer rectangle profile and extrude ---
        outer = cq.Workplane("XY").rect(outer_w, outer_h)
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Outer rect] Stack size: {outer.size()} (expected: 1 wire)")
    
        # --- Step 2: Create inner rectangle profile (for subtraction) ---
        inner = cq.Workplane("XY").rect(inner_w, inner_h)
    
        # --- Debug: Step 2 ---
        print(f"[Step 2 - Inner rect] inner_w={inner_w:.6f}, inner_h={inner_h:.6f}")
        print(f"[Step 2 - Inner rect] Stack size: {inner.size()} (expected: 1 wire)")
    
        # --- Step 3: Create hollow pipe by extruding outer and cutting inner ---
        # Build the hollow cross-section using Sketch API for clean subtraction
        pipe = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .extrude(extrusion)
            .faces(">Z").workplane()
            .rect(inner_w, inner_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        bb = pipe.val().BoundingBox()
        vol = pipe.val().Volume()
        outer_vol = outer_w * outer_h * extrusion
        inner_vol = inner_w * inner_h * extrusion
        expected_vol = outer_vol - inner_vol
        print(f"[Step 3 - Pipe] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Pipe] Expected BB: x={outer_w}, y={outer_h}, z={extrusion}")
        print(f"[Step 3 - Pipe] Volume: {vol:.6f}")
        print(f"[Step 3 - Pipe] Expected volume: {expected_vol:.6f}")
        print(f"[Step 3 - Pipe] Volume PASS: {abs(vol - expected_vol) < 0.0001}")
        face_count = pipe.faces().size()
        cyl_faces = pipe.faces("%Cylinder").size()
        print(f"[Step 3 - Pipe] Face count: {face_count} (expected: 8 for hollow rect pipe)")
        print(f"[Step 3 - Pipe] Cylindrical faces: {cyl_faces} (expected: 0)")
        print(f"[Step 3 - Pipe] BB x PASS: {abs(bb.xlen - outer_w) < 0.0001}")
        print(f"[Step 3 - Pipe] BB y PASS: {abs(bb.ylen - outer_h) < 0.0001}")
        print(f"[Step 3 - Pipe] BB z PASS: {abs(bb.zlen - extrusion) < 0.0001}")
    
        # --- Step 4: Rotate 90 degrees around X-axis ---
        # Rotation 90° around X: (x,y,z) -> (x, -z, y)
        # So the extrusion (Z) becomes Y, and Y becomes -Z... 
        # After rotation: xlen stays, ylen becomes extrusion, zlen becomes outer_h
        result = pipe.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # --- Debug: Step 4 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        print(f"[Step 4 - Rotated] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 4 - Rotated] Expected BB: x={outer_w}, y={extrusion}, z={outer_h}")
        print(f"[Step 4 - Rotated] Volume: {vol2:.6f} (should be same as before: {vol:.6f})")
        print(f"[Step 4 - Rotated] Volume preserved PASS: {abs(vol2 - vol) < 0.0001}")
        print(f"[Step 4 - Rotated] BB x PASS: {abs(bb2.xlen - outer_w) < 0.0001}")
        print(f"[Step 4 - Rotated] BB y PASS: {abs(bb2.ylen - extrusion) < 0.0001}")
        print(f"[Step 4 - Rotated] BB z PASS: {abs(bb2.zlen - outer_h) < 0.0001}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box checks after rotation
        assert abs(bb_f.xlen - outer_w) < TOL, f"X extent: expected {outer_w}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - extrusion) < TOL, f"Y extent (extrusion): expected {extrusion}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - outer_h) < TOL, f"Z extent: expected {outer_h}, got {bb_f.zlen}"
    
        # Volume check
        expected_vol_f = (outer_w * outer_h - inner_w * inner_h) * extrusion
        assert abs(vol_f - expected_vol_f) < 0.0001, (
            f"Volume: expected {expected_vol_f:.6f}, got {vol_f:.6f}"
        )
    
        # Face count: hollow rectangular pipe has 8 faces (4 outer walls + 4 inner walls + 2 annular end caps)
        # Actually: 2 end caps (annular) + 4 outer side faces + 4 inner side faces = 10 faces
        face_count_f = result.faces().size()
        print(f"[Final] Face count: {face_count_f}")
        assert face_count_f == 10, f"Face count: expected 10, got {face_count_f}"
    
        # No cylindrical faces
        cyl_f = result.faces("%Cylinder").size()
        assert cyl_f == 0, f"Cylindrical faces: expected 0, got {cyl_f}"
    
        # Volume is positive
        assert vol_f > 0, f"Volume should be positive, got {vol_f}"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Pipe: outer={outer_w}x{outer_h}, inner={inner_w:.6f}x{inner_h:.6f}, length={extrusion}")
        print(f"[Final] Rotated 90° around X-axis")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670256/gpt_generated.stl')
