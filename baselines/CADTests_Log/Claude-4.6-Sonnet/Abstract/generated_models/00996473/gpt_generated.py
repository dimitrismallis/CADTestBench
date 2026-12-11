import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---------------------------------------------------------------
        # Step 1: Create the base rectangular solid
        # Long rectangle: 80mm x 30mm, extruded 5mm
        # ---------------------------------------------------------------
        length = 80.0
        width  = 30.0
        height = 5.0
    
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base rect] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base rect] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base rect] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base rect] Faces: {face_count} (expected: 6 for a plain box)")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base rect] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Step 2: Add three through-holes in a triangular formation
        # Triangle layout (on top face, XY plane):
        #   Hole A: (-20, -8)  — bottom-left
        #   Hole B: (+20, -8)  — bottom-right
        #   Hole C: (  0, +8)  — top-center
        # Hole diameter: 5mm
        # ---------------------------------------------------------------
        hole_d   = 5.0
        hole_r   = hole_d / 2.0
        hole_positions = [(-20, -8), (20, -8), (0, 8)]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(hole_positions)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        single_hole_vol = math.pi * hole_r**2 * height
        expected_vol2 = expected_vol - 3 * single_hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        face_count2 = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.4f} (expected ~{expected_vol2:.4f})")
        print(f"[Step 2 - Holes] Volume delta: {abs(vol2 - expected_vol2):.4f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 3)")
        print(f"[Step 2 - Holes] Planar faces: {planar_faces}")
        print(f"[Step 2 - Holes] Total faces: {face_count2}")
        print(f"[Step 2 - Holes] Cyl faces {'PASS' if cyl_faces == 3 else 'MISMATCH: expected 3 cylindrical faces'}")
        vol_ok = abs(vol2 - expected_vol2) / expected_vol2 < 0.01
        print(f"[Step 2 - Holes] Volume {'PASS' if vol_ok else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Final object verification
        # ---------------------------------------------------------------
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        # Bounding box should still match the original rectangle
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen:.4f}"
    
        # Volume: solid minus 3 cylindrical holes
        final_vol = result.val().Volume()
        expected_final_vol = length * width * height - 3 * math.pi * hole_r**2 * height
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {final_vol:.2f}"
    
        # Exactly 3 cylindrical faces (one per hole)
        assert result.faces("%Cylinder").size() == 3, \
            f"Cylindrical faces: expected 3, got {result.faces('%Cylinder').size()}"
    
        # Total face count:
        # - 2 planar faces top/bottom (each has 3 holes cut out but remains 1 face each)
        # - 4 planar side faces
        # - 3 cylindrical wall faces (one per hole)
        # = 2 + 4 + 3 = 9 total faces
        total_faces = result.faces().size()
        assert total_faces == 9, \
            f"Total faces: expected 9, got {total_faces}"
    
        # Planar faces: 6 (2 top/bottom + 4 sides)
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count == 6, \
            f"Planar faces: expected 6, got {planar_face_count}"
    
        # Holes go all the way through: check that a point inside each hole cylinder
        # is NOT inside the solid
        solid_shape = result.val()
        for (hx, hy) in hole_positions:
            mid_z = height / 2.0
            inside = solid_shape.isInside((hx, hy, mid_z))
            assert not inside, \
                f"Point ({hx}, {hy}, {mid_z}) should be inside a hole (not solid), but isInside={inside}"
    
        # Verify hole centers are at correct XY positions using facesIntersectedByLine:
        # A vertical line through the center of each hole should intersect 0 faces
        # (the line passes through empty space inside the hole)
        for (hx, hy) in hole_positions:
            faces_hit = solid_shape.facesIntersectedByLine((hx, hy, -1.0), (0, 0, 1))
            assert len(faces_hit) == 0, \
                f"Line through hole center at ({hx},{hy}) should pass through empty space, hit {len(faces_hit)} faces"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00996473/gpt_generated.stl')
