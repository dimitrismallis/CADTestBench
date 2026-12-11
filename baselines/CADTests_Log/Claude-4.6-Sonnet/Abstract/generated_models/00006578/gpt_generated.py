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
        length   = 80.0   # X dimension
        width    = 60.0   # Y dimension
        height   = 5.0    # Z dimension (thickness)
        hole_d   = 5.0    # hole diameter
        margin   = 10.0   # distance from edge to hole center
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base plate] Volume: {vol:.4f} | Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base plate] Faces: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base plate] Volume check: {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Four corner holes ---
        # Use a construction rectangle whose vertices are at the hole centers.
        # The construction rect is (length - 2*margin) x (width - 2*margin),
        # centered on the plate, so each vertex sits margin mm from each edge.
        hole_rect_x = length - 2 * margin   # 60.0
        hole_rect_y = width  - 2 * margin   # 40.0
    
        result = (
            result
            .faces(">Z").workplane()
            .rect(hole_rect_x, hole_rect_y, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = 4 * math.pi * (hole_d / 2) ** 2 * height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"\n[Step 2 - Corner holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Corner holes] Volume: {vol2:.4f} | Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Corner holes] Cylindrical faces: {cyl_faces} (expected 4, one per hole)")
        print(f"[Step 2 - Corner holes] Total faces: {total_faces} (expected 14: 6 box + 4 cyl + 4 top rings)")
        print(f"[Step 2 - Corner holes] Dim check: {'PASS' if abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - width) < 0.01 and abs(bb2.zlen - height) < 0.01 else 'MISMATCH: bounding box changed unexpectedly'}")
        print(f"[Step 2 - Corner holes] Volume check: {'PASS' if abs(vol2 - expected_vol2) < 0.5 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Corner holes] Cyl face check: {'PASS' if cyl_faces == 4 else 'MISMATCH: wrong number of cylindrical faces'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box must match original plate (holes don't change outer dims)
        assert abs(bb_f.xlen - length) < TOL, \
            f"X dimension: expected {length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y dimension: expected {width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z dimension: expected {height}, got {bb_f.zlen:.4f}"
    
        # Volume: plate minus 4 cylindrical holes
        solid_vol = length * width * height
        hole_vol_total = 4 * math.pi * (hole_d / 2) ** 2 * height
        expected_final_vol = solid_vol - hole_vol_total
        assert abs(vol_f - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {vol_f:.2f}"
    
        # Exactly 4 cylindrical faces (one per hole)
        assert result.faces("%Cylinder").size() == 4, \
            f"Cylindrical faces: expected 4, got {result.faces('%Cylinder').size()}"
    
        # Holes go all the way through: check with facesIntersectedByLine
        # Each hole center is at (±30, ±20, 0) in plate coords
        shape = result.val()
        hole_centers = [
            ( (length/2 - margin),  (width/2 - margin), 0),
            (-(length/2 - margin),  (width/2 - margin), 0),
            ( (length/2 - margin), -(width/2 - margin), 0),
            (-(length/2 - margin), -(width/2 - margin), 0),
        ]
        for hc in hole_centers:
            faces_hit = shape.facesIntersectedByLine(hc, (0, 0, 1))
            assert len(faces_hit) == 0, \
                f"Hole at {hc} should be open (no face hit along Z), but got {len(faces_hit)} face(s)"
    
        # The plate center should be solid (inside the material)
        center_point = (0.0, 0.0, height / 2)
        assert shape.isInside(center_point), \
            f"Center of plate {center_point} should be inside the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00006578/gpt_generated.stl')
