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
        plate_length  = 80.0   # X dimension
        plate_width   = 40.0   # Y dimension
        plate_height  = 5.0    # Z dimension (thickness)
        hole_diameter = 6.0    # diameter of each hole
        hole_radius   = hole_diameter / 2.0
        hole_x_offset = 20.0   # ±X offset from center
        hole_y_offset = 5.0    # slight Y offset from centerline
    
        # --- Step 1: Create the rectangular base plate ---
        result = cq.Workplane("XY").rect(plate_length, plate_width).extrude(plate_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_length * plate_width * plate_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Plate] Expected:    x={plate_length:.2f}, y={plate_width:.2f}, z={plate_height:.2f}")
        print(f"[Step 1 - Base Plate] Volume: {vol:.4f} | Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base Plate] Face count: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Base Plate] Dims {'PASS' if abs(bb.xlen - plate_length) < 0.01 and abs(bb.ylen - plate_width) < 0.01 and abs(bb.zlen - plate_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base Plate] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Cut two symmetric holes through the plate ---
        # Holes at (+hole_x_offset, +hole_y_offset) and (-hole_x_offset, +hole_y_offset)
        # Both drilled along Z-axis (parallel to each other, symmetric about YZ plane)
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([
                ( hole_x_offset,  hole_y_offset),
                (-hole_x_offset,  hole_y_offset)
            ])
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol_each = math.pi * hole_radius**2 * plate_height
        expected_vol2 = expected_vol - 2 * hole_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        face_count2 = result.faces().size()
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.4f} | Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected 2, one per hole)")
        print(f"[Step 2 - Holes] Total face count: {face_count2}")
        print(f"[Step 2 - Holes] BBox unchanged: {'PASS' if abs(bb2.xlen - plate_length) < 0.01 and abs(bb2.ylen - plate_width) < 0.01 and abs(bb2.zlen - plate_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Cylindrical faces {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # --- Step 3: Verify hole positions using facesIntersectedByLine ---
        # A ray through a HOLE (void) intersects 0 faces (no material there).
        # A ray through SOLID material intersects 2 faces (top + bottom of plate).
        solid = result.val()
        faces_hole1 = solid.facesIntersectedByLine(
            (hole_x_offset, hole_y_offset, 10),
            (0, 0, -1)
        )
        faces_hole2 = solid.facesIntersectedByLine(
            (-hole_x_offset, hole_y_offset, 10),
            (0, 0, -1)
        )
        # Center of plate should be solid (no hole there)
        faces_center = solid.facesIntersectedByLine(
            (0, 0, 10),
            (0, 0, -1)
        )
        print(f"\n[Step 3 - Hole Verification via Ray]")
        print(f"  Ray through hole 1 (+{hole_x_offset}, +{hole_y_offset}): {len(faces_hole1)} face(s) (expected 0 — ray passes through void)")
        print(f"  Ray through hole 2 (-{hole_x_offset}, +{hole_y_offset}): {len(faces_hole2)} face(s) (expected 0 — ray passes through void)")
        print(f"  Ray through center (0, 0): {len(faces_center)} face(s) (expected 2 — top+bottom solid)")
        print(f"  Hole 1 ray {'PASS' if len(faces_hole1) == 0 else 'MISMATCH (expected 0)'}")
        print(f"  Hole 2 ray {'PASS' if len(faces_hole2) == 0 else 'MISMATCH (expected 0)'}")
        print(f"  Center ray {'PASS' if len(faces_center) == 2 else 'MISMATCH (expected 2)'}")
    
        # --- Step 4: Verify hole positions using isInside ---
        mid_z = plate_height / 2.0
        inside_hole1 = solid.isInside((hole_x_offset,  hole_y_offset, mid_z))
        inside_hole2 = solid.isInside((-hole_x_offset, hole_y_offset, mid_z))
        inside_center = solid.isInside((0, 0, mid_z))
        print(f"\n[Step 4 - isInside Check]")
        print(f"  Point inside hole 1 ({hole_x_offset}, {hole_y_offset}, {mid_z}): isInside={inside_hole1} (expected False — void)")
        print(f"  Point inside hole 2 (-{hole_x_offset}, {hole_y_offset}, {mid_z}): isInside={inside_hole2} (expected False — void)")
        print(f"  Point at center (0, 0, {mid_z}): isInside={inside_center} (expected True — solid)")
        print(f"  Hole 1 void {'PASS' if not inside_hole1 else 'MISMATCH'}")
        print(f"  Hole 2 void {'PASS' if not inside_hole2 else 'MISMATCH'}")
        print(f"  Center solid {'PASS' if inside_center else 'MISMATCH'}")
    
        # --- Step 5: Symmetry check ---
        com = cq.Shape.centerOfMass(solid)
        print(f"\n[Step 5 - Symmetry Check]")
        print(f"  Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"  X symmetry (expected ~0): {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"  Z center (expected ~{plate_height/2:.2f}): {'PASS' if abs(com.z - plate_height/2) < 0.1 else 'MISMATCH'}")
    
        # =========================================================
        # --- Final object verification ---
        # =========================================================
        TOL = 0.01
        VOL_TOL_REL = 0.005  # 0.5% relative tolerance
    
        # 1. Bounding box must match plate dimensions exactly
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - plate_length) < TOL, \
            f"X dimension: expected {plate_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - plate_width) < TOL, \
            f"Y dimension: expected {plate_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - plate_height) < TOL, \
            f"Z dimension: expected {plate_height}, got {bb_final.zlen}"
    
        # 2. Volume must equal plate minus two cylindrical holes
        vol_final = result.val().Volume()
        expected_vol_final = plate_length * plate_width * plate_height - 2 * math.pi * hole_radius**2 * plate_height
        assert abs(vol_final - expected_vol_final) / expected_vol_final < VOL_TOL_REL, \
            f"Volume: expected ~{expected_vol_final:.4f}, got {vol_final:.4f}"
    
        # 3. Exactly 2 cylindrical faces (one per hole)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # 4. Total face count must be greater than 6 (holes added faces)
        total_faces = result.faces().size()
        assert total_faces > 6, \
            f"Face count should be > 6 after cutting holes, got {total_faces}"
    
        # 5. Symmetry: center of mass X ≈ 0 (holes are symmetric about YZ plane)
        com_final = cq.Shape.centerOfMass(result.val())
        assert abs(com_final.x) < TOL, \
            f"Center of mass X should be ~0 (symmetric holes), got {com_final.x:.6f}"
    
        # 6. Center of mass Z ≈ plate_height/2 (symmetric in Z)
        assert abs(com_final.z - plate_height / 2.0) < TOL, \
            f"Center of mass Z should be ~{plate_height/2:.2f}, got {com_final.z:.6f}"
    
        # 7. Ray through each hole center intersects 0 faces (hole is a void — no material)
        solid_final = result.val()
        ray1 = solid_final.facesIntersectedByLine(
            (hole_x_offset, hole_y_offset, 10), (0, 0, -1)
        )
        ray2 = solid_final.facesIntersectedByLine(
            (-hole_x_offset, hole_y_offset, 10), (0, 0, -1)
        )
        assert len(ray1) == 0, \
            f"Ray through hole 1 should intersect 0 faces (void), got {len(ray1)}"
        assert len(ray2) == 0, \
            f"Ray through hole 2 should intersect 0 faces (void), got {len(ray2)}"
    
        # 8. Ray through solid center intersects 2 faces (top + bottom)
        ray_center = solid_final.facesIntersectedByLine((0, 0, 10), (0, 0, -1))
        assert len(ray_center) == 2, \
            f"Ray through solid center should intersect 2 faces, got {len(ray_center)}"
    
        # 9. Center of plate is solid (isInside = True)
        assert solid_final.isInside((0, 0, plate_height / 2)), \
            "Center of plate should be solid (inside the shape)"
    
        # 10. Points inside each hole should NOT be inside the solid
        assert not solid_final.isInside((hole_x_offset, hole_y_offset, plate_height / 2)), \
            f"Point inside hole 1 at ({hole_x_offset}, {hole_y_offset}, {plate_height/2}) should NOT be inside the solid"
        assert not solid_final.isInside((-hole_x_offset, hole_y_offset, plate_height / 2)), \
            f"Point inside hole 2 at (-{hole_x_offset}, {hole_y_offset}, {plate_height/2}) should NOT be inside the solid"
    
        # 11. Holes are parallel: both drilled along Z-axis — verify by checking
        #     that the two cylindrical faces have axes parallel to Z
        cyl_face_list = result.faces("%Cylinder").vals()
        assert len(cyl_face_list) == 2, \
            f"Expected exactly 2 cylindrical faces, got {len(cyl_face_list)}"
        for i, face in enumerate(cyl_face_list):
            face_bb = face.BoundingBox()
            # A cylinder drilled along Z has equal xlen and ylen ≈ hole_diameter
            assert abs(face_bb.xlen - hole_diameter) < TOL, \
                f"Cyl face {i} xlen: expected {hole_diameter}, got {face_bb.xlen:.4f}"
            assert abs(face_bb.ylen - hole_diameter) < TOL, \
                f"Cyl face {i} ylen: expected {hole_diameter}, got {face_bb.ylen:.4f}"
            assert abs(face_bb.zlen - plate_height) < TOL, \
                f"Cyl face {i} zlen: expected {plate_height}, got {face_bb.zlen:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00033093/gpt_generated.stl')
