import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        L = 10.0       # side length of square (and triangle legs)
        depth = 2.0    # extrusion depth
    
        # --- Step 1: Build the combined 2D profile as a closed wire ---
        # Vertices of the combined shape (square + right-angle triangle on top):
        # (0,0) -> (L,0) -> (L,L) -> (0,2L) -> (0,0)
        # Square occupies (0,0)-(L,L), triangle adds (0,L)-(L,L)-(0,2L)
        # The right angle of the triangle is at (0,L), legs along x (to L,L) and y (to 0,2L)
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(L, 0)
            .lineTo(L, L)
            .lineTo(0, 2 * L)
            .close()
            .extrude(depth)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Profile+Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Profile+Extrude] Expected: x={L:.2f}, y={2*L:.2f}, z={depth:.2f}")
        vol = result.val().Volume()
        # Area of quadrilateral: square (L*L) + triangle (0.5*L*L) = 1.5*L^2
        expected_area = 1.5 * L * L
        expected_vol = expected_area * depth
        print(f"[Step 1 - Profile+Extrude] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        face_count = result.faces().size()
        print(f"[Step 1 - Profile+Extrude] Face count: {face_count}")
        # A prism from a quadrilateral has: 2 end faces + 4 side faces = 6 faces
        print(f"[Step 1 - Profile+Extrude] Expected faces: 6")
        x_ok = abs(bb.xlen - L) < 0.01
        y_ok = abs(bb.ylen - 2 * L) < 0.01
        z_ok = abs(bb.zlen - depth) < 0.01
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.01
        print(f"[Step 1 - Profile+Extrude] BBox {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH'}")
        print(f"[Step 1 - Profile+Extrude] Volume {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Profile+Extrude] Faces {'PASS' if face_count == 6 else 'MISMATCH: got ' + str(face_count)}")
    
        # --- Debug: Verify shape geometry ---
        # Check that the shape contains the square region center
        center_square = (L / 2, L / 2, depth / 2)
        inside_square = result.val().isInside(center_square)
        print(f"[Debug] Center of square region {center_square} inside solid: {inside_square} (expected True)")
    
        # Check that the triangle region center is inside
        # Triangle centroid: ((0+L+0)/3, (L+L+2L)/3) = (L/3, 4L/3)
        center_tri = (L / 3, 4 * L / 3, depth / 2)
        inside_tri = result.val().isInside(center_tri)
        print(f"[Debug] Center of triangle region {center_tri} inside solid: {inside_tri} (expected True)")
    
        # Check that a point outside the shape is not inside
        outside_pt = (L + 1, L + 1, depth / 2)
        outside = result.val().isInside(outside_pt)
        print(f"[Debug] Point outside {outside_pt} inside solid: {outside} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - L) < TOL, f"X extent: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * L) < TOL, f"Y extent: expected {2*L}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Z extent: expected {depth}, got {bb.zlen}"
    
        # Volume check: area = L^2 + 0.5*L^2 = 1.5*L^2, vol = 1.5*L^2 * depth
        expected_vol = 1.5 * L * L * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: quadrilateral prism has 6 faces (2 end caps + 4 lateral)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # The shape should contain the center of the square sub-region
        assert result.val().isInside((L / 2, L / 2, depth / 2)), \
            "Square region center should be inside the solid"
    
        # The shape should contain the centroid of the triangle sub-region
        assert result.val().isInside((L / 3, 4 * L / 3, depth / 2)), \
            "Triangle region centroid should be inside the solid"
    
        # A point clearly outside the shape should not be inside
        assert not result.val().isInside((L + 1, L + 1, depth / 2)), \
            "Point outside the shape should not be inside the solid"
    
        # Bounding box min/max checks
        assert abs(bb.xmin) < TOL, f"xmin should be ~0, got {bb.xmin}"
        assert abs(bb.xmax - L) < TOL, f"xmax should be ~{L}, got {bb.xmax}"
        assert abs(bb.ymin) < TOL, f"ymin should be ~0, got {bb.ymin}"
        assert abs(bb.ymax - 2 * L) < TOL, f"ymax should be ~{2*L}, got {bb.ymax}"
        assert abs(bb.zmin) < TOL, f"zmin should be ~0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, f"zmax should be ~{depth}, got {bb.zmax}"
    
        # Planar faces: all 6 faces of this prism are planar
        planar_count = result.faces("%Plane").size()
        assert planar_count == 6, \
            f"All faces should be planar, expected 6, got {planar_count}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672359/gpt_generated.stl')
