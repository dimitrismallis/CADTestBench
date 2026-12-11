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
        sq_size   = 100.0   # square side length
        thickness = 5.0     # extrusion depth
        tri_leg   = 60.0    # leg length of the right triangle cutout
    
        # --- Step 1: Create the large square extruded plate ---
        # Square centered at origin: x in [-50, 50], y in [-50, 50], z in [0, 5]
        result = cq.Workplane("XY").box(sq_size, sq_size, thickness,
                                        centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = sq_size * sq_size * thickness
        print(f"[Step 1 - Square plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Square plate] Expected: {sq_size} x {sq_size} x {thickness}")
        print(f"[Step 1 - Square plate] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Square plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Square plate] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 1 - Square plate] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 1 - Square plate] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        pass1 = (abs(bb.xlen - sq_size) < 0.01 and abs(bb.ylen - sq_size) < 0.01
                 and abs(bb.zlen - thickness) < 0.01)
        print(f"[Step 1 - Square plate] {'PASS' if pass1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Define the right-triangle cutout ---
        # Bottom-right corner of the square is at (50, -50).
        # Right angle of the triangle sits at this corner.
        # One leg goes LEFT along the bottom edge:  from (50, -50) to (50 - tri_leg, -50)
        # Other leg goes UP along the right edge:   from (50, -50) to (50, -50 + tri_leg)
        # Triangle vertices (in XY plane):
        #   A = (50,       -50)        <- right-angle corner (bottom-right of square)
        #   B = (50-60,    -50) = (-10, -50)  <- along bottom edge
        #   C = (50,       -50+60) = (50, 10) <- along right edge
    
        half = sq_size / 2.0   # = 50
        A = (half,          -half)
        B = (half - tri_leg, -half)
        C = (half,          -half + tri_leg)
    
        print(f"\n[Step 2 - Triangle vertices]")
        print(f"  A (right-angle corner) = {A}")
        print(f"  B (along bottom edge)  = {B}")
        print(f"  C (along right edge)   = {C}")
    
        # Build the triangular prism as a separate solid to cut with
        # We draw the triangle on the XY plane and extrude it through the thickness
        tri_wire = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
        )
    
        # Extrude the triangle to match the plate thickness (with a small extra to ensure clean cut)
        tri_solid = tri_wire.extrude(thickness + 1.0)
    
        # --- Debug: Step 2 ---
        bb2 = tri_solid.val().BoundingBox()
        vol2 = tri_solid.val().Volume()
        expected_tri_vol = 0.5 * tri_leg * tri_leg * (thickness + 1.0)
        print(f"\n[Step 2 - Triangle prism] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Triangle prism] Volume: {vol2:.2f} (expected ~{expected_tri_vol:.2f})")
        print(f"[Step 2 - Triangle prism] Faces: {tri_solid.faces().size()} (expected: 5 for triangular prism)")
        pass2 = abs(vol2 - expected_tri_vol) / expected_tri_vol < 0.05
        print(f"[Step 2 - Triangle prism] {'PASS' if pass2 else 'MISMATCH: triangle volume wrong'}")
    
        # --- Step 3: Cut the triangle from the plate ---
        result = result.cut(tri_solid)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # Volume after cut = square volume - triangle area * thickness
        tri_area = 0.5 * tri_leg * tri_leg
        expected_vol3 = sq_size * sq_size * thickness - tri_area * thickness
        print(f"\n[Step 3 - After triangle cut] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - After triangle cut] Volume: {vol3:.2f} (expected: {expected_vol3:.2f})")
        face_count3 = result.faces().size()
        print(f"[Step 3 - After triangle cut] Faces: {face_count3}")
        # After cutting a triangle from a box: original 6 faces, remove 1 bottom face portion,
        # remove 1 right face portion, add 1 hypotenuse face, net faces = 7
        print(f"[Step 3 - After triangle cut] Expected faces: 7 (box 6 + 1 hypotenuse - 0 removed)")
        pass3 = abs(vol3 - expected_vol3) / expected_vol3 < 0.05
        print(f"[Step 3 - After triangle cut] {'PASS' if pass3 else 'MISMATCH: volume after cut wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
    
        # Bounding box: x should still span from -50 to +50 (xlen=100)
        # but after cutting the bottom-right triangle, the bounding box in x and y
        # remains the same because the cut is internal to the square boundary
        # Actually: B=(-10,-50) so xmin stays at -50, xmax stays at 50 → xlen=100
        # C=(50,10) so ymin stays at -50, ymax stays at 50 → ylen=100
        assert abs(bb_f.xlen - sq_size) < TOL, \
            f"BBox xlen: expected {sq_size}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - sq_size) < TOL, \
            f"BBox ylen: expected {sq_size}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - thickness) < TOL, \
            f"BBox zlen: expected {thickness}, got {bb_f.zlen:.4f}"
    
        # Volume check
        tri_area = 0.5 * tri_leg * tri_leg
        expected_final_vol = sq_size * sq_size * thickness - tri_area * thickness
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.02, \
            f"Volume: expected {expected_final_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 7 faces expected
        # Top face (1), bottom face split into L-shape (1), 
        # left side (1), top side (1), right side above C (1), bottom side left of B (1), hypotenuse (1)
        face_count_f = result.faces().size()
        assert face_count_f == 7, \
            f"Face count: expected 7, got {face_count_f}"
    
        # The right-angle corner of the triangle aligns with the square's bottom-right corner
        # Check that the point (50, -50, 0) is NOT inside the solid (it was cut away)
        solid_shape = result.val()
        corner_point = (half, -half, thickness / 2.0)
        assert not solid_shape.isInside(corner_point), \
            f"Bottom-right corner {corner_point} should be outside (cut away) but is inside"
    
        # Check that the center of the square is still inside the solid
        center_point = (0.0, 0.0, thickness / 2.0)
        assert solid_shape.isInside(center_point), \
            f"Center {center_point} should be inside the solid but is not"
    
        # Check that a point in the triangle region is outside
        # Point inside the triangle: e.g., (45, -45, thickness/2) — near the cut corner
        tri_interior = (45.0, -45.0, thickness / 2.0)
        assert not solid_shape.isInside(tri_interior), \
            f"Point {tri_interior} should be outside (in triangle cutout) but is inside"
    
        # Check that a point clearly in the remaining solid is inside
        # e.g., top-left area: (-40, 40, thickness/2)
        solid_interior = (-40.0, 40.0, thickness / 2.0)
        assert solid_shape.isInside(solid_interior), \
            f"Point {solid_interior} should be inside the solid but is not"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00673788/gpt_generated.stl')
