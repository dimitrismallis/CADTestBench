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
        height = 0.103604
        length = 0.725228
    
        # --- Step 1: Define vertices ---
        v0 = (0, 0)
        v1 = (length, 0)
        v2 = (0.932436, length / 4 + 0.0155)
        v3 = (1.05676, length / 2)
        v4 = (0.932436, length - (length / 4 + 0.0155))
        v5 = (length, length)
        v6 = (0, length)
    
        vertices = [v0, v1, v2, v3, v4, v5, v6]
    
        print(f"[Step 1 - Vertices]")
        for i, v in enumerate(vertices):
            print(f"  v{i} = {v}")
        print(f"  Total vertices: {len(vertices)}")
    
        # Compute approximate bounding box of 2D profile
        xs = [v[0] for v in vertices]
        ys = [v[1] for v in vertices]
        print(f"  X range: [{min(xs):.6f}, {max(xs):.6f}], width = {max(xs)-min(xs):.6f}")
        print(f"  Y range: [{min(ys):.6f}, {max(ys):.6f}], height_2d = {max(ys)-min(ys):.6f}")
        print(f"  Expected X range: [0, ~1.05676], Y range: [0, {length:.6f}]")
    
        # --- Step 2: Build the 2D profile using Workplane ---
        # Draw the polygon by connecting vertices in order
        result = (
            cq.Workplane("XY")
            .moveTo(v0[0], v0[1])
            .lineTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .lineTo(v4[0], v4[1])
            .lineTo(v5[0], v5[1])
            .lineTo(v6[0], v6[1])
            .close()
        )
    
        # --- Debug: Step 2 ---
        wire_count = result.wires().size()
        print(f"\n[Step 2 - 2D Profile]")
        print(f"  Wire count: {wire_count} (expected: 1)")
        print(f"  {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 3: Extrude the profile ---
        result = result.extrude(height)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        print(f"\n[Step 3 - Extrude]")
        print(f"  BoundingBox: x=[{bb.xmin:.4f},{bb.xmax:.4f}] xlen={bb.xlen:.6f}")
        print(f"               y=[{bb.ymin:.4f},{bb.ymax:.4f}] ylen={bb.ylen:.6f}")
        print(f"               z=[{bb.zmin:.4f},{bb.zmax:.4f}] zlen={bb.zlen:.6f}")
        print(f"  Expected: xlen~1.05676, ylen~{length:.6f}, zlen~{height:.6f}")
        print(f"  Volume: {vol:.6f}")
        print(f"  Face count: {face_count} (expected: 9 = 7 sides + 2 caps)")
        print(f"  xlen PASS: {abs(bb.xlen - 1.05676) < 0.001}")
        print(f"  ylen PASS: {abs(bb.ylen - length) < 0.001}")
        print(f"  zlen PASS: {abs(bb.zlen - height) < 0.001}")
    
        # Compute expected area of the 2D polygon using shoelace formula
        n = len(vertices)
        area_2d = 0.0
        for i in range(n):
            j = (i + 1) % n
            area_2d += vertices[i][0] * vertices[j][1]
            area_2d -= vertices[j][0] * vertices[i][1]
        area_2d = abs(area_2d) / 2.0
        expected_vol = area_2d * height
        print(f"  2D polygon area (shoelace): {area_2d:.6f}")
        print(f"  Expected volume: {expected_vol:.6f}")
        print(f"  Volume PASS: {abs(vol - expected_vol) / expected_vol < 0.01}")
    
        # --- Step 4: Translate and rotate for proper orientation ---
        # The shape is currently in XY plane, extruded in Z.
        # For proper orientation: rotate so the extrusion axis aligns with X,
        # and the shape face is in the YZ plane.
        # Rotate -90 degrees about Y axis: Z->X, X->-Z
        # Then translate to place at origin properly.
    
        # Rotate 90 degrees about Y axis to bring the face into YZ plane
        # and extrusion direction along X axis
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Debug: Step 4a - After rotation ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 4a - After rotation about Y]")
        print(f"  BoundingBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"  x=[{bb.xmin:.4f},{bb.xmax:.4f}]")
        print(f"  y=[{bb.ymin:.4f},{bb.ymax:.4f}]")
        print(f"  z=[{bb.zmin:.4f},{bb.zmax:.4f}]")
        print(f"  Expected: xlen~{height:.6f}, ylen~{length:.6f}, zlen~1.05676")
    
        # Translate to move the object so its minimum corner is at origin
        result = result.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    
        # --- Debug: Step 4b - After translation ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 4b - After translation to origin]")
        print(f"  BoundingBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"  x=[{bb.xmin:.4f},{bb.xmax:.4f}]")
        print(f"  y=[{bb.ymin:.4f},{bb.ymax:.4f}]")
        print(f"  z=[{bb.zmin:.4f},{bb.zmax:.4f}]")
        print(f"  xmin~0 PASS: {abs(bb.xmin) < 0.001}")
        print(f"  ymin~0 PASS: {abs(bb.ymin) < 0.001}")
        print(f"  zmin~0 PASS: {abs(bb.zmin) < 0.001}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - height) < TOL, f"xlen: expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - length) < TOL, f"ylen: expected {length}, got {bb.ylen}"
        assert abs(bb.zlen - 1.05676) < TOL, f"zlen: expected ~1.05676, got {bb.zlen}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: 7 side faces + 2 end caps = 9
        fc = result.faces().size()
        assert fc == 9, f"Face count: expected 9, got {fc}"
    
        # Minimum corner at origin
        assert abs(bb.xmin) < TOL, f"xmin: expected 0, got {bb.xmin}"
        assert abs(bb.ymin) < TOL, f"ymin: expected 0, got {bb.ymin}"
        assert abs(bb.zmin) < TOL, f"zmin: expected 0, got {bb.zmin}"
    
        # Volume is positive
        assert vol > 0, f"Volume should be positive, got {vol}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"  Final BBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"  Final Volume: {vol:.6f}")
        print(f"  Final Face count: {fc}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00039777/gpt_generated.stl')
