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
        sq = 20.0        # square side length
        rect_w = 3.0     # rectangle width (extension beyond square edge)
        rect_h = 6.0     # rectangle height = 2 * rect_w
        depth  = 3.0     # extrusion depth
    
        half_sq   = sq / 2.0       # 10.0
        half_rh   = rect_h / 2.0   # 3.0
    
        # --- Step 1: Sketch the closed profile on XY plane ---
        # Trace the outline clockwise starting from bottom-left corner of square:
        # The shape is:
        #   Square corners: (±10, ±10)
        #   Left rectangle: x from -13 to -10, y from -3 to +3
        #   Right rectangle: x from +10 to +13, y from -3 to +3
        #
        # Trace outline (counter-clockwise when viewed from +Z):
        # Start at bottom-left corner of square: (-10, -10)
        # Go right along bottom edge to bottom-right corner: (10, -10)
        # Go up to where right rectangle starts (bottom): (10, -3)
        # Go right into right rectangle: (13, -3)
        # Go up through right rectangle: (13, 3)
        # Go left back to square edge: (10, 3)
        # Go up to top-right corner: (10, 10)
        # Go left along top edge to top-left corner: (-10, 10)
        # Go down to where left rectangle starts (top): (-10, 3)
        # Go left into left rectangle: (-13, 3)
        # Go down through left rectangle: (-13, -3)
        # Go right back to square edge: (-10, -3)
        # Go down to bottom-left corner: (-10, -10)  [close]
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_sq, -half_sq)                    # (-10, -10)
            .lineTo( half_sq, -half_sq)                    # (10, -10)
            .lineTo( half_sq, -half_rh)                    # (10, -3)
            .lineTo( half_sq + rect_w, -half_rh)           # (13, -3)
            .lineTo( half_sq + rect_w,  half_rh)           # (13,  3)
            .lineTo( half_sq,  half_rh)                    # (10,  3)
            .lineTo( half_sq,  half_sq)                    # (10, 10)
            .lineTo(-half_sq,  half_sq)                    # (-10, 10)
            .lineTo(-half_sq,  half_rh)                    # (-10,  3)
            .lineTo(-half_sq - rect_w,  half_rh)           # (-13,  3)
            .lineTo(-half_sq - rect_w, -half_rh)           # (-13, -3)
            .lineTo(-half_sq, -half_rh)                    # (-10, -3)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.wires().size()
        print(f"[Step 1 - Sketch] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Sketch] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = result.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={sq + 2*rect_w:.2f}, y={sq:.2f}, z={depth:.2f}")
        print(f"[Step 2 - Extrude] xlen PASS={abs(bb.xlen - (sq + 2*rect_w)) < 0.01}")
        print(f"[Step 2 - Extrude] ylen PASS={abs(bb.ylen - sq) < 0.01}")
        print(f"[Step 2 - Extrude] zlen PASS={abs(bb.zlen - depth) < 0.01}")
    
        vol = result.val().Volume()
        # Volume = square area + 2 * rectangle area, all * depth
        sq_area   = sq * sq
        rect_area = rect_w * rect_h
        expected_vol = (sq_area + 2 * rect_area) * depth
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume PASS={abs(vol - expected_vol) / expected_vol < 0.01}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # The profile has 12 edges → 12 side faces + 2 (top + bottom) = 14 faces
        print(f"[Step 2 - Extrude] Face count PASS={face_count == 14}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - (sq + 2*rect_w)) < TOL, \
            f"X extent: expected {sq + 2*rect_w}, got {bb.xlen}"
        assert abs(bb.ylen - sq) < TOL, \
            f"Y extent: expected {sq}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb.zlen}"
    
        # Volume check
        expected_vol = (sq * sq + 2 * rect_w * rect_h) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: 12-sided profile → 12 lateral faces + 2 caps = 14
        assert result.faces().size() == 14, \
            f"Face count: expected 14, got {result.faces().size()}"
    
        # Top and bottom faces exist
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # All faces are planar (no cylinders)
        assert result.faces("%Plane").size() == 14, \
            f"Planar face count: expected 14, got {result.faces('%Plane').size()}"
    
        # Bounding box center should be at x=0, y=0, z=depth/2
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z - depth/2) < TOL, f"Center Z: expected {depth/2}, got {center.z}"
    
        # The shape extends to ±(half_sq + rect_w) in X
        assert abs(bb.xmin - (-(half_sq + rect_w))) < TOL, \
            f"xmin: expected {-(half_sq + rect_w)}, got {bb.xmin}"
        assert abs(bb.xmax - (half_sq + rect_w)) < TOL, \
            f"xmax: expected {half_sq + rect_w}, got {bb.xmax}"
    
        # The shape extends to ±half_sq in Y
        assert abs(bb.ymin - (-half_sq)) < TOL, \
            f"ymin: expected {-half_sq}, got {bb.ymin}"
        assert abs(bb.ymax - half_sq) < TOL, \
            f"ymax: expected {half_sq}, got {bb.ymax}"
    
        print("[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997065/gpt_generated.stl')
