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
        plate_l = 80.0   # plate length (X)
        plate_w = 60.0   # plate width (Y)
        plate_h = 8.0    # plate height (Z) — "slight" extrusion
    
        hole_l = 40.0    # inner rect length (X) — ~1/4 area of plate
        hole_w = 30.0    # inner rect width (Y)
        gap    = 5.0     # gap between inner rect bottom and plate bottom
    
        # Plate is centered at origin: Y from -plate_w/2 to +plate_w/2
        # Inner rect bottom edge at: -plate_w/2 + gap = -30 + 5 = -25
        # Inner rect center Y: -25 + hole_w/2 = -25 + 15 = -10
        hole_center_y = -plate_w / 2 + gap + hole_w / 2
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").rect(plate_l, plate_w).extrude(plate_h)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_l * plate_w * plate_h
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected: {plate_l} x {plate_w} x {plate_h}")
        print(f"[Step 1 - Base plate] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_l) < 0.01 and abs(bb.ylen - plate_w) < 0.01 and abs(bb.zlen - plate_h) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create inner rectangle sketch on top face and cut through ---
        # Select the top face, create a workplane, draw the inner rect offset to bottom
        result = (
            result
            .faces(">Z").workplane()
            .center(0, hole_center_y)          # shift origin to inner rect center
            .rect(hole_l, hole_w)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = hole_l * hole_w * plate_h
        expected_vol2 = expected_vol - hole_vol
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Cut hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cut hole] Volume: {vol2:.2f} (expected: ~{expected_vol2:.2f})")
        print(f"[Step 2 - Cut hole] Total faces: {face_count}")
        print(f"[Step 2 - Cut hole] Planar faces: {plane_faces}")
        print(f"[Step 2 - Cut hole] Cylindrical faces: {cyl_faces} (expected: 0 — rect hole)")
        print(f"[Step 2 - Cut hole] Volume PASS: {abs(vol2 - expected_vol2) < 0.5}")
        print(f"[Step 2 - Cut hole] BBox unchanged PASS: {abs(bb2.xlen - plate_l) < 0.01 and abs(bb2.ylen - plate_w) < 0.01 and abs(bb2.zlen - plate_h) < 0.01}")
    
        solid = result.val()
        hole_center_x = 0.0
        hole_center_z = plate_h / 2
    
        # Point inside the hole (center of hole, mid-height) — should NOT be inside solid
        point_in_hole = (hole_center_x, hole_center_y, hole_center_z)
        # Point in solid region near top of plate — should be inside solid
        point_in_solid = (hole_center_x, plate_w / 2 - gap / 2, hole_center_z)
        # Point in gap region (below hole, still plate material) — should be inside solid
        point_in_gap = (0.0, -plate_w / 2 + gap / 2, plate_h / 2)
    
        in_hole = solid.isInside(point_in_hole)
        in_solid = solid.isInside(point_in_solid)
        in_gap = solid.isInside(point_in_gap)
        print(f"[Step 2 - Cut hole] Point in hole region is inside solid: {in_hole} (expected: False)")
        print(f"[Step 2 - Cut hole] Point in solid region is inside solid: {in_solid} (expected: True)")
        print(f"[Step 2 - Cut hole] Point in gap region is inside solid: {in_gap} (expected: True)")
        print(f"[Step 2 - Cut hole] Hole check PASS: {not in_hole and in_solid and in_gap}")
    
        # Line through hole center (vertical) — through-hole means 0 faces intersected (open both ends)
        faces_through_hole = solid.facesIntersectedByLine(
            (hole_center_x, hole_center_y, -1.0),
            (0, 0, 1)
        )
        # Line through solid region (vertical) — should intersect 2 faces (bottom and top of plate)
        faces_through_solid = solid.facesIntersectedByLine(
            (hole_center_x, plate_w / 2 - gap / 2, -1.0),
            (0, 0, 1)
        )
        print(f"[Step 2 - Cut hole] Faces intersected by line through hole center: {len(faces_through_hole)} (expected: 0 — through-hole, open both ends)")
        print(f"[Step 2 - Cut hole] Faces intersected by line through solid region: {len(faces_through_solid)} (expected: 2 — bottom and top of plate)")
        print(f"[Step 2 - Cut hole] Line-through-hole PASS: {len(faces_through_hole) == 0}")
        print(f"[Step 2 - Cut hole] Line-through-solid PASS: {len(faces_through_solid) == 2}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box should still match the outer plate
        assert abs(bb_f.xlen - plate_l) < TOL, \
            f"X extent: expected {plate_l}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - plate_w) < TOL, \
            f"Y extent: expected {plate_w}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - plate_h) < TOL, \
            f"Z extent: expected {plate_h}, got {bb_f.zlen}"
    
        # Volume: plate minus rectangular hole
        expected_final_vol = plate_l * plate_w * plate_h - hole_l * hole_w * plate_h
        assert abs(vol_f - expected_final_vol) < 0.5, \
            f"Volume: expected {expected_final_vol:.2f}, got {vol_f:.2f}"
    
        # No cylindrical faces (rectangular hole, not circular)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Face count: original box 6 faces; rectangular through-hole adds 4 inner walls,
        # top and bottom faces each get a rectangular cutout (still 1 face each with inner wire)
        # Total expected: 6 + 4 = 10 planar faces
        total_faces = result.faces().size()
        assert total_faces == 10, \
            f"Face count: expected 10 (6 outer + 4 hole walls), got {total_faces}"
    
        # Through-hole: line through hole center should intersect 0 faces (open both ends)
        assert len(faces_through_hole) == 0, \
            f"Through-hole check: line through hole center should intersect 0 faces, got {len(faces_through_hole)}"
    
        # Solid region: line through solid should intersect 2 faces (bottom + top of plate)
        assert len(faces_through_solid) == 2, \
            f"Solid region check: line through solid should intersect 2 faces, got {len(faces_through_solid)}"
    
        # Point inside hole should NOT be inside solid
        assert not solid.isInside(point_in_hole), \
            f"Point {point_in_hole} should be outside solid (inside hole), but isInside returned True"
    
        # Point in solid region should be inside solid
        assert solid.isInside(point_in_solid), \
            f"Point {point_in_solid} should be inside solid, but isInside returned False"
    
        # Point in gap region (plate material below hole) should be inside solid
        assert solid.isInside(point_in_gap), \
            f"Point in gap region {point_in_gap} should be inside solid, but isInside returned False"
    
        # Hole dimensions: inner rect is ~1/4 area of plate
        plate_area = plate_l * plate_w
        hole_area = hole_l * hole_w
        ratio = hole_area / plate_area
        assert 0.20 <= ratio <= 0.30, \
            f"Hole area ratio: expected ~0.25 (1/4), got {ratio:.3f}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00684686/gpt_generated.stl')
