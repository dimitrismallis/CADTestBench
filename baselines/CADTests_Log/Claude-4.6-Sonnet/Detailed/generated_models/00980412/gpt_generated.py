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
        base = 0.037173
        height = 0.759401
        thickness = 0.015931  # extrusion thickness
        wall = 0.003          # wall thickness for hollow
    
        # --- Step 1: Define outer triangle vertices (right angle at origin) ---
        # Right angle at (0,0), base along X, height along Y
        A = (0.0, 0.0)
        B = (base, 0.0)
        C = (0.0, height)
    
        print(f"[Step 1 - Outer triangle] A={A}, B={B}, C={C}")
        print(f"[Step 1 - Outer triangle] base={base}, height={height}, thickness={thickness}")
        print(f"[Step 1 - Outer triangle] height > 2*base: {height > 2*base} (expected True)")
    
        # --- Step 2: Compute inner (inset) triangle vertices ---
        hyp_len = math.sqrt(base**2 + height**2)
        # Inset hypotenuse line: height*x + base*y = height*base - wall*hyp_len
        rhs = height * base - wall * hyp_len
    
        # Corner Ai: intersection of x=wall and y=wall (right angle corner)
        Ai = (wall, wall)
    
        # Corner Bi: intersection of y=wall and inset hypotenuse
        # height*x + base*wall = rhs => x = (rhs - base*wall)/height
        Bi_x = (rhs - base * wall) / height
        Bi = (Bi_x, wall)
    
        # Corner Ci: intersection of x=wall and inset hypotenuse
        # height*wall + base*y = rhs => y = (rhs - height*wall)/base
        Ci_y = (rhs - height * wall) / base
        Ci = (wall, Ci_y)
    
        print(f"[Step 2 - Inner triangle] Ai={Ai}, Bi={Bi}, Ci={Ci}")
        print(f"[Step 2] Bi_x={Bi_x:.6f} < base={base:.6f}: {'PASS' if Bi_x < base else 'MISMATCH'}")
        print(f"[Step 2] Ci_y={Ci_y:.6f} < height={height:.6f}: {'PASS' if Ci_y < height else 'MISMATCH'}")
    
        # --- Step 3: Build outer solid triangle prism ---
        # Draw outer triangle as a closed wire and extrude
        outer_prism = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
            .extrude(thickness)
        )
    
        # --- Debug: Step 3 ---
        bb_outer = outer_prism.val().BoundingBox()
        vol_outer = outer_prism.val().Volume()
        outer_area = 0.5 * base * height
        expected_vol_outer = outer_area * thickness
        print(f"[Step 3 - Outer prism] BoundingBox: x={bb_outer.xlen:.6f}, y={bb_outer.ylen:.6f}, z={bb_outer.zlen:.6f}")
        print(f"[Step 3 - Outer prism] Expected: x={base:.6f}, y={height:.6f}, z={thickness:.6f}")
        print(f"[Step 3 - Outer prism] Volume: {vol_outer:.8f}, Expected: {expected_vol_outer:.8f}")
        print(f"[Step 3 - Outer prism] X: {'PASS' if abs(bb_outer.xlen - base) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Outer prism] Y: {'PASS' if abs(bb_outer.ylen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Outer prism] Z: {'PASS' if abs(bb_outer.zlen - thickness) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Outer prism] Faces: {outer_prism.faces().size()} (expected 5 for solid triangle prism)")
    
        # --- Step 4: Build inner solid triangle prism (to be cut out) ---
        # Make it slightly taller to ensure clean boolean cut
        cut_extra = thickness * 0.1
        inner_prism = (
            cq.Workplane("XY")
            .moveTo(Ai[0], Ai[1])
            .lineTo(Bi[0], Bi[1])
            .lineTo(Ci[0], Ci[1])
            .close()
            .extrude(thickness + cut_extra)
        )
    
        # --- Debug: Step 4 ---
        bb_inner = inner_prism.val().BoundingBox()
        vol_inner = inner_prism.val().Volume()
        inner_area = 0.5 * abs((Bi[0]-Ai[0])*(Ci[1]-Ai[1]) - (Ci[0]-Ai[0])*(Bi[1]-Ai[1]))
        print(f"[Step 4 - Inner prism] BoundingBox: x={bb_inner.xlen:.6f}, y={bb_inner.ylen:.6f}, z={bb_inner.zlen:.6f}")
        print(f"[Step 4 - Inner prism] Volume: {vol_inner:.8f}")
        print(f"[Step 4 - Inner prism] Inner area: {inner_area:.8f}")
        print(f"[Step 4 - Inner prism] Faces: {inner_prism.faces().size()} (expected 5 for solid triangle prism)")
    
        # --- Step 5: Cut inner prism from outer prism to create hollow ---
        result = outer_prism.cut(inner_prism)
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hollow_area = outer_area - inner_area
        expected_vol = hollow_area * thickness
        print(f"[Step 5 - Hollow prism] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 5 - Hollow prism] Expected: x={base:.6f}, y={height:.6f}, z={thickness:.6f}")
        print(f"[Step 5 - Hollow prism] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 5 - Hollow prism] Volume match: {'PASS' if abs(vol - expected_vol)/expected_vol < 0.05 else 'MISMATCH'}")
        print(f"[Step 5 - Hollow prism] X: {'PASS' if abs(bb.xlen - base) < 0.001 else 'MISMATCH'}")
        print(f"[Step 5 - Hollow prism] Y: {'PASS' if abs(bb.ylen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 5 - Hollow prism] Z: {'PASS' if abs(bb.zlen - thickness) < 0.001 else 'MISMATCH'}")
        face_count = result.faces().size()
        print(f"[Step 5 - Hollow prism] Faces: {face_count} (expected 8 for hollow triangle prism)")
    
        # --- Step 6: Verify hollow by checking interior points ---
        solid_shape = result.val()
    
        # Point inside the wall material (near corner A, within wall thickness)
        wall_point = (wall * 0.3, wall * 0.3, thickness * 0.5)
        # Point in the hollow interior (well inside the inner triangle)
        interior_point = (wall * 3, wall * 3, thickness * 0.5)
    
        wall_inside = solid_shape.isInside(wall_point)
        interior_inside = solid_shape.isInside(interior_point)
        print(f"[Step 6 - Hollow check] Wall point {wall_point} inside solid: {wall_inside} (expected True)")
        print(f"[Step 6 - Hollow check] Interior point {interior_point} inside solid: {interior_inside} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - base) < TOL, \
            f"X dim: expected {base:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - height) < TOL, \
            f"Y dim: expected {height:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - thickness) < TOL, \
            f"Z dim: expected {thickness:.6f}, got {bb.zlen:.6f}"
    
        # Height > 2 * base (design requirement)
        assert height > 2 * base, \
            f"Height {height} should be > 2 * base {2*base}"
    
        # Volume: hollow must be less than solid, and match expected
        vol = result.val().Volume()
        solid_vol = outer_area * thickness
        assert vol > 0, f"Volume must be positive, got {vol}"
        assert vol < solid_vol, \
            f"Hollow volume {vol:.8f} must be less than solid volume {solid_vol:.8f}"
        assert abs(vol - expected_vol) / expected_vol < 0.05, \
            f"Volume: expected ~{expected_vol:.8f}, got {vol:.8f}"
    
        # Face count: 8 for hollow triangular prism
        assert result.faces().size() == 8, \
            f"Expected 8 faces for hollow triangle prism, got {result.faces().size()}"
    
        # Hollow interior check
        assert not solid_shape.isInside(interior_point), \
            f"Interior point {interior_point} should be outside (hollow), but is inside"
    
        # Wall material check
        assert solid_shape.isInside(wall_point), \
            f"Wall point {wall_point} should be inside solid material, but is outside"
    
        # Bounding box center
        center = solid_shape.CenterOfBoundBox()
        print(f"[Final] Center of bounding box: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        assert abs(center.x - base/2) < TOL, \
            f"Center X: expected {base/2:.6f}, got {center.x:.6f}"
        assert abs(center.y - height/2) < TOL, \
            f"Center Y: expected {height/2:.6f}, got {center.y:.6f}"
        assert abs(center.z - thickness/2) < TOL, \
            f"Center Z: expected {thickness/2:.6f}, got {center.z:.6f}"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00980412/gpt_generated.stl')
