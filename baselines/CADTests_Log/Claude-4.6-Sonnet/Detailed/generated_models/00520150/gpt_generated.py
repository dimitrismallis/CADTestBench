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
        total_length = 0.75   # X extent
        total_width  = 0.75   # Y extent
        height       = 0.1875 # Z extrusion height
        # L-shape: cut upper-right quadrant (half x half)
        cut_x = total_length / 2.0   # 0.375
        cut_y = total_width  / 2.0   # 0.375
    
        # --- Step 1: Define the L-shaped 2D profile as a closed wire ---
        # Vertices of the L (counter-clockwise, starting at origin corner)
        # Bottom-left → Bottom-right → Mid-right → Mid-mid → Mid-top → Top-left → close
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(total_length, 0)
            .lineTo(total_length, cut_y)
            .lineTo(cut_x, cut_y)
            .lineTo(cut_x, total_width)
            .lineTo(0, total_width)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.wires().size()
        print(f"[Step 1 - L Profile Wire] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - L Profile Wire] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the L-shaped profile ---
        result = result.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # L-shape area = total_length*total_width - cut_x*cut_y (missing upper-right quadrant)
        # But wait: the cut is (total_length - cut_x) * (total_width - cut_y) = 0.375 * 0.375
        # Actually the missing piece is from x=[cut_x, total_length], y=[cut_y, total_width]
        # = (total_length - cut_x) * (total_width - cut_y) = 0.375 * 0.375
        missing_area = (total_length - cut_x) * (total_width - cut_y)
        l_area = total_length * total_width - missing_area
        expected_vol = l_area * height
        face_count = result.faces().size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BB: x={total_length:.4f}, y={total_width:.4f}, z={height:.4f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 8 for L-shape solid)")
        print(f"[Step 2 - Extrude] BB X {'PASS' if abs(bb.xlen - total_length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BB Y {'PASS' if abs(bb.ylen - total_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BB Z {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces {'PASS' if face_count == 8 else 'MISMATCH: expected 8 faces'}")
    
        # --- Debug: Step 2 continued - check planar and other faces ---
        planar_faces = result.faces("%Plane").size()
        cyl_faces    = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 8)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 0)")
    
        # --- Debug: Step 2 - check inside point ---
        solid = result.val()
        # A point inside the bottom leg of the L
        inside_bottom = solid.isInside((0.375, 0.1875, 0.09375))
        # A point in the cut-out region (should be outside)
        outside_cutout = solid.isInside((0.5625, 0.5625, 0.09375))
        print(f"[Step 2 - Extrude] Point in bottom leg inside: {inside_bottom} (expected: True)")
        print(f"[Step 2 - Extrude] Point in cutout outside: {not outside_cutout} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - total_length) < TOL, \
            f"BB X: expected {total_length}, got {bb.xlen}"
        assert abs(bb.ylen - total_width) < TOL, \
            f"BB Y: expected {total_width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"BB Z: expected {height}, got {bb.zlen}"
    
        # Volume check
        missing_area = (total_length - cut_x) * (total_width - cut_y)
        l_area = total_length * total_width - missing_area
        expected_vol = l_area * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: L-shape solid has 8 faces (top, bottom, 6 side faces)
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # All faces should be planar
        assert result.faces("%Plane").size() == 8, \
            f"Planar faces: expected 8, got {result.faces('%Plane').size()}"
    
        # Inside/outside checks
        solid = result.val()
        assert solid.isInside((0.375, 0.1875, 0.09375)), \
            "Point (0.375, 0.1875, 0.09375) should be inside the L-shape"
        assert solid.isInside((0.1875, 0.5625, 0.09375)), \
            "Point (0.1875, 0.5625, 0.09375) should be inside the left leg of L"
        assert not solid.isInside((0.5625, 0.5625, 0.09375)), \
            "Point (0.5625, 0.5625, 0.09375) should be OUTSIDE (in the cutout)"
    
        # Z extents
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, \
            f"Z max: expected {height}, got {bb.zmax}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520150/gpt_generated.stl')
