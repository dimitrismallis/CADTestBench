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
        rect_length = 80.0   # X dimension
        rect_width  = 50.0   # Y dimension
        rect_height = 5.0    # marginal extrusion height (Z)
        hole_diam   = 8.0    # small circular hole diameter
        hole_margin = 12.0   # distance from each edge to hole center (top-right corner)
    
        # --- Step 1: Draw rectangle sketch and extrude marginally ---
        result = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Rectangle Extrusion]")
        print(f"  BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"  Expected:    x={rect_length:.2f}, y={rect_width:.2f}, z={rect_height:.2f}")
        print(f"  Volume: {vol:.4f} | Expected: {expected_vol:.4f}")
        print(f"  Face count: {face_count} (expected 6 for a box)")
        print(f"  BBox PASS: {abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - rect_height) < 0.01}")
        print(f"  Volume PASS: {abs(vol - expected_vol) < 0.1}")
        print(f"  Faces PASS: {face_count == 6}")
    
        # --- Step 2: Create a small circular hole in the top-right corner ---
        # The box is centered at origin, so:
        #   top-right corner is at (+rect_length/2, +rect_width/2)
        #   hole center offset inward by hole_margin from each edge
        hole_x = rect_length / 2.0 - hole_margin   # +28.0
        hole_y = rect_width  / 2.0 - hole_margin   # +13.0
    
        result = (
            result
            .faces(">Z").workplane()
            .center(hole_x, hole_y)
            .hole(hole_diam)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * (hole_diam / 2.0) ** 2 * rect_height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        face_count2 = result.faces().size()
        print(f"\n[Step 2 - Circular Hole in Top-Right Corner]")
        print(f"  BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"  Expected:    x={rect_length:.2f}, y={rect_width:.2f}, z={rect_height:.2f}")
        print(f"  Volume: {vol2:.4f} | Expected (approx): {expected_vol2:.4f}")
        print(f"  Cylindrical faces: {cyl_faces} (expected 1 for one hole)")
        print(f"  Total face count: {face_count2}")
        # Face count reasoning:
        #   - 4 side faces (unchanged)
        #   - 1 bottom face (now annular ring with hole)
        #   - 1 top face (now annular ring with hole)
        #   - 1 cylindrical wall of the hole
        #   Total = 7
        print(f"  Expected face count: 7 (4 sides + 1 annular bottom + 1 annular top + 1 cyl wall)")
        print(f"  BBox unchanged PASS: {abs(bb2.xlen - rect_length) < 0.01 and abs(bb2.ylen - rect_width) < 0.01 and abs(bb2.zlen - rect_height) < 0.01}")
        print(f"  Volume reduced PASS: {vol2 < vol}")
        print(f"  Cylindrical face PASS: {cyl_faces == 1}")
        print(f"  Face count PASS: {face_count2 == 7}")
    
        # Verify hole position by checking a point inside the hole is NOT inside the solid
        hole_center_3d = (hole_x, hole_y, rect_height / 2.0)
        point_in_hole = result.val().isInside(hole_center_3d)
        print(f"  Point at hole center {hole_center_3d} isInside solid: {point_in_hole} (expected False)")
        print(f"  Hole position PASS: {not point_in_hole}")
    
        # Verify a point away from the hole IS inside the solid
        point_in_solid = (-20.0, -10.0, rect_height / 2.0)
        inside_solid = result.val().isInside(point_in_solid)
        print(f"  Point in solid body {point_in_solid} isInside solid: {inside_solid} (expected True)")
        print(f"  Solid body PASS: {inside_solid}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        # Bounding box must match original rectangle dimensions
        assert abs(bb_f.xlen - rect_length) < TOL, \
            f"X dimension: expected {rect_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - rect_width) < TOL, \
            f"Y dimension: expected {rect_width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - rect_height) < TOL, \
            f"Z dimension (height): expected {rect_height}, got {bb_f.zlen}"
    
        # Volume must be reduced by the hole
        final_vol = result.val().Volume()
        hole_vol_exact = math.pi * (hole_diam / 2.0) ** 2 * rect_height
        expected_final_vol = rect_length * rect_width * rect_height - hole_vol_exact
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.4f}, got {final_vol:.4f}"
    
        # Must have exactly 1 cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # The hole center must NOT be inside the solid
        assert not result.val().isInside((hole_x, hole_y, rect_height / 2.0)), \
            f"Hole center should be outside solid, but isInside returned True"
    
        # A point well inside the solid body must be inside
        assert result.val().isInside((-20.0, -10.0, rect_height / 2.0)), \
            f"Point in solid body should be inside, but isInside returned False"
    
        # Total face count: 7 faces expected
        # Breakdown: 4 side faces + 1 annular top face + 1 annular bottom face + 1 cylindrical hole wall
        assert result.faces().size() == 7, \
            f"Total faces: expected 7, got {result.faces().size()}"
    
        # Planar faces: 4 sides + 1 annular top + 1 annular bottom = 6
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672352/gpt_generated.stl')
