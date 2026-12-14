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
        side = 20.0       # square side length
        radius = side / 2  # semi-circle radius = 10mm (fits exactly on top edge)
        depth = 10.0      # extrusion depth
    
        # --- Step 1: Build the 2D profile (square + semi-circle on top) ---
        # Profile drawn in XY plane, centered on X axis:
        # Square corners: (-10, -10), (10, -10), (10, 10), (-10, 10)
        # Semi-circle: center at (0, 10), radius=10, arc from (10,10) to (-10,10) going up
    
        result = (
            cq.Workplane("XY")
            .moveTo(-side/2, -side/2)          # bottom-left
            .lineTo( side/2, -side/2)          # bottom edge → bottom-right
            .lineTo( side/2,  side/2)          # right edge  → top-right
            .threePointArc((0, side/2 + radius), (-side/2, side/2))  # semi-circle arc over top
            .lineTo(-side/2, -side/2)          # left edge back to bottom-left
            .close()
            .extrude(depth)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Profile+Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Profile+Extrude] Expected: x={side:.2f}, y={side + radius:.2f}, z={depth:.2f}")
        vol = result.val().Volume()
        # Volume = (square area + semi-circle area) * depth
        sq_area = side * side
        sc_area = math.pi * radius**2 / 2
        expected_vol = (sq_area + sc_area) * depth
        print(f"[Step 1 - Profile+Extrude] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        face_count = result.faces().size()
        print(f"[Step 1 - Profile+Extrude] Face count: {face_count}")
        # Expected faces: front, back, bottom, left, right, curved (cylinder) = 6
        print(f"[Step 1 - Profile+Extrude] {'PASS' if abs(bb.xlen - side) < 0.01 and abs(bb.ylen - (side + radius)) < 0.01 and abs(bb.zlen - depth) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 1 - Profile+Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Face types ---
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Faces] Planar faces: {planar_faces}, Cylindrical faces: {cyl_faces}")
        # Expected: 5 planar (front, back, bottom, left, right) + 1 cylindrical (semi-circle sweep)
        print(f"[Step 1 - Faces] {'PASS' if planar_faces == 5 and cyl_faces == 1 else 'MISMATCH: face types wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - side) < TOL, f"X extent: expected {side}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - (side + radius)) < TOL, f"Y extent: expected {side + radius}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - depth) < TOL, f"Z extent: expected {depth}, got {bb.zlen:.4f}"
    
        # Bounding box position: centered on X, bottom at y=-10, top at y=20
        assert abs(bb.xmin - (-side/2)) < TOL, f"xmin: expected {-side/2}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - ( side/2)) < TOL, f"xmax: expected { side/2}, got {bb.xmax:.4f}"
        assert abs(bb.ymin - (-side/2)) < TOL, f"ymin: expected {-side/2}, got {bb.ymin:.4f}"
        assert abs(bb.ymax - ( side/2 + radius)) < TOL, f"ymax: expected {side/2 + radius}, got {bb.ymax:.4f}"
    
        # Volume check
        sq_area = side * side
        sc_area = math.pi * radius**2 / 2
        expected_vol = (sq_area + sc_area) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face type checks
        assert result.faces("%Plane").size() == 5, \
            f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Total face count
        total_faces = result.faces().size()
        assert total_faces == 6, f"Total faces: expected 6, got {total_faces}"
    
        # The solid should contain a point inside the square region
        assert result.val().isInside((0, 0, depth/2)), "Center of square region should be inside solid"
        # The solid should contain a point inside the semi-circle region
        assert result.val().isInside((0, side/2 + radius/2, depth/2)), "Center of semi-circle region should be inside solid"
        # The solid should NOT contain a point outside (above the semi-circle)
        assert not result.val().isInside((0, side/2 + radius + 1, depth/2)), "Point above semi-circle should be outside solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00984488/gpt_generated.stl')
