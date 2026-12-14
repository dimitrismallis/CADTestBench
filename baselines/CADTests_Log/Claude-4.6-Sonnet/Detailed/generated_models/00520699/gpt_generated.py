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
        # --- Step 1: Create the base cylinder (bulb of thermometer) ---
        # Diameter = 0.15, radius = 0.075, height = 0.0375
        cyl_radius = 0.075
        cyl_height = 0.0375
    
        cylinder = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height)
    
        # --- Debug: Step 1 ---
        bb = cylinder.val().BoundingBox()
        vol = cylinder.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Cylinder] Expected: x={0.15:.5f}, y={0.15:.5f}, z={cyl_height:.5f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Cylinder] Faces: {cylinder.faces().size()}")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - 0.15) < 0.001 and abs(bb.zlen - cyl_height) < 0.001 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Create the rectangle stem ---
        # Dimensions: 0.691425 (length) x 0.093715 (width) x 0.02625 (height)
        rect_length = 0.691425
        rect_width  = 0.093715
        rect_height = 0.02625
    
        # The rectangle should extend from the circle (cylinder).
        # Position: center the width on the cylinder center (Y), 
        # start the length at the cylinder center (X=0) and extend in +X direction.
        # Use centered=(False, True, False) so it starts at X=0 and extends in +X,
        # centered in Y, starting at Z=0.
        # Actually, we want it to start at the edge of the cylinder and extend outward.
        # The cylinder is centered at origin. The rectangle should start at X=0 (cylinder center)
        # and extend to X=rect_length, centered in Y.
        # We'll place the workplane at origin and use centered=(False, True, False).
    
        rect_stem = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height, 
                 centered=(False, True, False))
        )
    
        # --- Debug: Step 2 ---
        bb2 = rect_stem.val().BoundingBox()
        vol2 = rect_stem.val().Volume()
        expected_vol2 = rect_length * rect_width * rect_height
        print(f"[Step 2 - Rectangle] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Rectangle] Expected: x={rect_length:.6f}, y={rect_width:.6f}, z={rect_height:.6f}")
        print(f"[Step 2 - Rectangle] Volume: {vol2:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 2 - Rectangle] Faces: {rect_stem.faces().size()}")
        print(f"[Step 2 - Rectangle] {'PASS' if abs(bb2.xlen - rect_length) < 0.001 and abs(bb2.ylen - rect_width) < 0.001 and abs(bb2.zlen - rect_height) < 0.001 else 'MISMATCH: rectangle dimensions wrong'}")
    
        # --- Step 3: Union the cylinder and rectangle ---
        # The rectangle starts at X=0 (cylinder center) and extends in +X.
        # The cylinder is centered at origin (X=0, Y=0).
        # The rectangle height (0.02625) < cylinder height (0.0375), so it's shorter.
        # Both start at Z=0 (bottom). The rectangle top is at Z=0.02625, cylinder top at Z=0.0375.
        # This matches "extruded slightly less than the cylinder".
    
        # Get the solid shapes and union them
        cyl_solid = cylinder.val()
        rect_solid = rect_stem.val()
    
        # Union using CadQuery boolean
        combined = cylinder.union(rect_stem)
    
        # --- Debug: Step 3 ---
        bb3 = combined.val().BoundingBox()
        vol3 = combined.val().Volume()
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Union] Expected x >= {rect_length:.6f} (rect extends from center)")
        print(f"[Step 3 - Union] Volume: {vol3:.8f}")
        print(f"[Step 3 - Union] Faces: {combined.faces().size()}")
        # X should span from -cyl_radius to rect_length
        expected_xlen = rect_length + cyl_radius
        print(f"[Step 3 - Union] Expected xlen ~{expected_xlen:.6f}, got {bb3.xlen:.6f}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.xlen - expected_xlen) < 0.005 else 'MISMATCH: union X extent wrong'}")
    
        # --- Step 4: Rotate the assembly ---
        # Rotate 90 degrees around the Y-axis to orient the thermometer vertically
        # (so the long stem points upward in Z direction)
        # After rotation: the stem that was along X will now point along Z (upward)
        # and the cylinder (bulb) will be at the bottom.
    
        # Rotate -90° around Y axis: X -> -Z, Z -> X
        # This makes the stem go upward (+Z) and the bulb at the bottom
        result = combined.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - Rotated] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Rotated] Volume: {vol4:.8f}")
        print(f"[Step 4 - Rotated] Faces: {result.faces().size()}")
        # After -90° Y rotation: old X becomes Z, old Z becomes -X
        # xlen should be ~cyl_height (0.0375), ylen ~rect_width (0.093715), zlen ~rect_length+cyl_radius
        print(f"[Step 4 - Rotated] Expected zlen ~{expected_xlen:.6f}")
        print(f"[Step 4 - Rotated] {'PASS' if bb4.zlen > 0.5 else 'MISMATCH: rotation may be wrong'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # After -90° Y rotation:
        # - Z extent should be the original X extent = rect_length + cyl_radius ≈ 0.766425
        # - X extent should be the original Z extent = cyl_height = 0.0375
        # - Y extent should remain = max(cyl_diameter, rect_width) = 0.15
    
        expected_zlen = rect_length + cyl_radius  # ~0.766425
        expected_xlen_rot = cyl_height            # 0.0375
        expected_ylen_rot = 0.15                  # cylinder diameter
    
        print(f"\n[Final] BoundingBox: x={bb_final.xlen:.6f}, y={bb_final.ylen:.6f}, z={bb_final.zlen:.6f}")
        print(f"[Final] Volume: {vol_final:.8f}")
    
        # Z extent (height of thermometer after rotation)
        assert abs(bb_final.zlen - expected_zlen) < TOL, \
            f"Z extent: expected ~{expected_zlen:.5f}, got {bb_final.zlen:.5f}"
    
        # X extent (thickness after rotation, should be cylinder height)
        assert abs(bb_final.xlen - expected_xlen_rot) < TOL, \
            f"X extent: expected ~{expected_xlen_rot:.5f}, got {bb_final.xlen:.5f}"
    
        # Y extent (width, should be cylinder diameter = 0.15)
        assert abs(bb_final.ylen - expected_ylen_rot) < TOL, \
            f"Y extent: expected ~{expected_ylen_rot:.5f}, got {bb_final.ylen:.5f}"
    
        # Volume should be positive and reasonable
        # Approximate: cylinder vol + rect vol (minus overlap)
        approx_vol = expected_vol + expected_vol2
        assert vol_final > 0, "Volume must be positive"
        assert vol_final < approx_vol * 1.1, \
            f"Volume too large: expected < {approx_vol*1.1:.6f}, got {vol_final:.6f}"
        assert vol_final > approx_vol * 0.5, \
            f"Volume too small: expected > {approx_vol*0.5:.6f}, got {vol_final:.6f}"
    
        # Should have cylindrical faces (from the cylinder bulb)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face, got {cyl_faces}"
    
        print(f"[Final] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520699/gpt_generated.stl')
