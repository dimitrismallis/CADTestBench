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
        rect_w = 80.0       # base rectangle width  (X)
        rect_h = 40.0       # base rectangle height (Y)
        extrude_d = 5.0     # slight extrusion depth (Z)
    
        hole_w = rect_w / 8.0   # 10.0 mm
        hole_h = rect_h / 8.0   #  5.0 mm
    
        # "close to the bottom" → center the hole near the bottom edge
        # Bottom edge of base rect is at Y = -rect_h/2 = -20
        # Place hole center at Y = -rect_h/2 + hole_h/2 + 2  (2mm margin from edge)
        hole_y = -rect_h / 2.0 + hole_h / 2.0 + 2.0   # = -20 + 2.5 + 2 = -15.5
        hole_x = 0.0  # centered horizontally
    
        # --- Step 1: Base extruded rectangle ---
        result = cq.Workplane("XY").rect(rect_w, rect_h).extrude(extrude_d)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_w * rect_h * extrude_d
        face_count = result.faces().size()
        print(f"[Step 1 - Base rect] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base rect] Expected:    x={rect_w:.2f}, y={rect_h:.2f}, z={extrude_d:.2f}")
        print(f"[Step 1 - Base rect] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 1 - Base rect] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb.xlen - rect_w) < 0.01 and abs(bb.ylen - rect_h) < 0.01 and abs(bb.zlen - extrude_d) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base rect] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Cut rectangular hole (1/8th size, centered near bottom) ---
        # Work on the top face, move to hole center, draw the hole rect, cut through all
        result = (
            result
            .faces(">Z").workplane()
            .center(hole_x, hole_y)
            .rect(hole_w, hole_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = hole_w * hole_h * extrude_d
        expected_vol2 = expected_vol - hole_vol
        face_count2 = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Hole cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hole cut] Expected BB unchanged: x={rect_w:.2f}, y={rect_h:.2f}, z={extrude_d:.2f}")
        print(f"[Step 2 - Hole cut] Volume: {vol2:.4f} (expected: {expected_vol2:.4f})")
        print(f"[Step 2 - Hole cut] Faces: {face_count2} (expected: 10 — 6 original + 4 hole walls)")
        print(f"[Step 2 - Hole cut] Planar faces: {planar_faces}")
        print(f"[Step 2 - Hole cut] BB {'PASS' if abs(bb2.xlen - rect_w) < 0.01 and abs(bb2.ylen - rect_h) < 0.01 and abs(bb2.zlen - extrude_d) < 0.01 else 'MISMATCH: bounding box changed unexpectedly'}")
        print(f"[Step 2 - Hole cut] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.01 else 'MISMATCH'}")
    
        # Verify hole is actually present by checking a point inside the hole is NOT inside the solid
        # Hole center in 3D: (hole_x, hole_y, extrude_d/2)
        solid_shape = result.val()
        point_in_hole = (hole_x, hole_y, extrude_d / 2.0)
        point_in_solid = (0.0, 10.0, extrude_d / 2.0)  # well away from hole
        print(f"[Step 2 - Hole cut] Point in hole {point_in_hole} isInside solid: {solid_shape.isInside(point_in_hole)} (expected: False)")
        print(f"[Step 2 - Hole cut] Point in solid {point_in_solid} isInside solid: {solid_shape.isInside(point_in_solid)} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box should match original rectangle extents
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - rect_w) < TOL, f"X extent: expected {rect_w}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - rect_h) < TOL, f"Y extent: expected {rect_h}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - extrude_d) < TOL, f"Z extent: expected {extrude_d}, got {bb_f.zlen}"
    
        # Volume: base minus hole
        expected_final_vol = rect_w * rect_h * extrude_d - hole_w * hole_h * extrude_d
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < TOL, (
            f"Volume: expected {expected_final_vol:.4f}, got {actual_vol:.4f}"
        )
    
        # Face count: 6 (box) + 4 (hole walls: 2 long sides + 2 short sides) = 10
        # Top and bottom faces each get a rectangular hole cut → still 2 planar faces each
        # but the top/bottom now have inner loops → still counted as 1 face each in OCCT
        actual_faces = result.faces().size()
        assert actual_faces == 10, f"Face count: expected 10, got {actual_faces}"
    
        # All faces should be planar (rectangular hole → no cylindrical faces)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        planar_f = result.faces("%Plane").size()
        assert planar_f == 10, f"Planar faces: expected 10, got {planar_f}"
    
        # Hole is actually a through-hole: point at hole center should be outside solid
        solid_f = result.val()
        assert not solid_f.isInside(point_in_hole), (
            f"Point {point_in_hole} should be outside solid (inside hole), but isInside returned True"
        )
    
        # A point well within the solid body (away from hole) should be inside
        assert solid_f.isInside(point_in_solid), (
            f"Point {point_in_solid} should be inside solid, but isInside returned False"
        )
    
        # Hole dimensions: check via facesIntersectedByLine along Z through hole center
        faces_hit = solid_f.facesIntersectedByLine(
            (hole_x, hole_y, -1.0),   # start below solid
            (0, 0, 1),                 # along +Z
        )
        assert len(faces_hit) == 0, (
            f"Line through hole center should hit 0 faces (open hole), got {len(faces_hit)}"
        )
    
        # Hole center X should be 0 (centered horizontally)
        assert abs(hole_x - 0.0) < TOL, f"Hole X center: expected 0, got {hole_x}"
    
        # Hole Y center should be close to bottom: within bottom quarter of rect
        bottom_quarter_limit = -rect_h / 2.0 + rect_h / 4.0  # = -10
        assert hole_y < bottom_quarter_limit, (
            f"Hole Y center {hole_y:.2f} should be in bottom quarter (< {bottom_quarter_limit:.2f})"
        )
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521025/gpt_generated.stl')
