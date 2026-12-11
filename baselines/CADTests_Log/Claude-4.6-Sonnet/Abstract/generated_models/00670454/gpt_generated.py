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
        page_width  = 210.0   # X dimension
        page_height = 297.0   # Y dimension
        page_thick  =   3.0   # Z dimension (small extrusion)
        hole_diam   =   6.0   # hole-puncher hole diameter
        hole_radius =   hole_diam / 2.0
    
        # Holes are on the LEFT side of the page:
        # x offset from left edge (left edge is at x = -page_width/2)
        hole_x_from_left = 15.0
        hole_x = -page_width / 2.0 + hole_x_from_left  # absolute x in centered coords
    
        # Two holes: one near top, one near bottom
        hole_y_top    =  100.0
        hole_y_bottom = -100.0
    
        # --- Step 1: Create the base rectangular page ---
        result = cq.Workplane("XY").box(page_width, page_height, page_thick)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = page_width * page_height * page_thick
        print(f"[Step 1 - Base page] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base page] Expected:    x={page_width:.2f}, y={page_height:.2f}, z={page_thick:.2f}")
        print(f"[Step 1 - Base page] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base page] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base page] {'PASS' if abs(bb.xlen - page_width) < 0.01 and abs(bb.ylen - page_height) < 0.01 and abs(bb.zlen - page_thick) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add top-left hole ---
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_x, hole_y_top)])
            .hole(hole_diam)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol_single = math.pi * hole_radius**2 * page_thick
        expected_vol2 = expected_vol - hole_vol_single
        cyl_faces_2 = result.faces("%Cylinder").size()
        total_faces_2 = result.faces().size()
        print(f"[Step 2 - Top hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Top hole] Volume: {vol2:.4f} (expected ~{expected_vol2:.4f})")
        print(f"[Step 2 - Top hole] Cylindrical faces: {cyl_faces_2} (expected: 1)")
        print(f"[Step 2 - Top hole] Total faces: {total_faces_2}")
        print(f"[Step 2 - Top hole] {'PASS' if cyl_faces_2 == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Step 3: Add bottom-left hole ---
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_x, hole_y_bottom)])
            .hole(hole_diam)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol - 2 * hole_vol_single
        cyl_faces_3 = result.faces("%Cylinder").size()
        total_faces_3 = result.faces().size()
        plane_faces_3 = result.faces("%Plane").size()
        print(f"[Step 3 - Bottom hole] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Bottom hole] Volume: {vol3:.4f} (expected ~{expected_vol3:.4f})")
        print(f"[Step 3 - Bottom hole] Cylindrical faces: {cyl_faces_3} (expected: 2)")
        print(f"[Step 3 - Bottom hole] Total faces: {total_faces_3}")
        print(f"[Step 3 - Bottom hole] Planar faces: {plane_faces_3}")
        print(f"[Step 3 - Bottom hole] {'PASS' if cyl_faces_3 == 2 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_REL = 0.01  # 1% relative tolerance
    
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box should still match the page dimensions
        assert abs(bb_final.xlen - page_width)  < TOL, \
            f"X dimension: expected {page_width}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - page_height) < TOL, \
            f"Y dimension: expected {page_height}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - page_thick)  < TOL, \
            f"Z dimension: expected {page_thick}, got {bb_final.zlen}"
    
        # Volume: page minus two cylindrical holes
        expected_vol_final = page_width * page_height * page_thick - 2 * math.pi * hole_radius**2 * page_thick
        assert abs(vol_final - expected_vol_final) / expected_vol_final < VOL_TOL_REL, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # Should have exactly 2 cylindrical faces (one per hole)
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 2, \
            f"Cylindrical faces: expected 2, got {n_cyl}"
    
        # Planar faces: 6 original box faces remain as planar faces.
        # The top and bottom faces have inner holes (wires) but are still single planar faces.
        n_plane = result.faces("%Plane").size()
        assert n_plane == 6, \
            f"Planar faces: expected 6 (box faces with holes cut through), got {n_plane}"
    
        # Total faces: 6 planar + 2 cylindrical = 8
        n_total = result.faces().size()
        assert n_total == 8, \
            f"Total faces: expected 8 (6 planar + 2 cylindrical), got {n_total}"
    
        # Holes should be on the left side: check that the cylindrical face centers have x < 0
        cyl_faces = result.faces("%Cylinder").vals()
        for i, face in enumerate(cyl_faces):
            cx = face.Center().x
            assert cx < 0, \
                f"Hole {i} cylindrical face center x={cx:.2f} should be negative (left side)"
    
        # Verify hole positions via point-inside checks:
        # Points inside the holes (mid-thickness z=0) should NOT be inside the solid
        solid = result.val()
        top_hole_center    = cq.Vector(hole_x, hole_y_top,    0)
        bottom_hole_center = cq.Vector(hole_x, hole_y_bottom, 0)
        assert not solid.isInside(top_hole_center), \
            f"Top hole center should be outside the solid (it's a hole)"
        assert not solid.isInside(bottom_hole_center), \
            f"Bottom hole center should be outside the solid (it's a hole)"
    
        # A point in the solid body (right side, center height) should be inside
        body_point = cq.Vector(50, 0, 0)
        assert solid.isInside(body_point), \
            f"Body point {body_point} should be inside the solid"
    
        # Verify the two holes are at different Y positions (one top, one bottom)
        cyl_centers_y = sorted([face.Center().y for face in cyl_faces])
        assert cyl_centers_y[0] < 0, \
            f"Bottom hole Y center should be negative, got {cyl_centers_y[0]:.2f}"
        assert cyl_centers_y[1] > 0, \
            f"Top hole Y center should be positive, got {cyl_centers_y[1]:.2f}"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"  Page: {page_width} x {page_height} x {page_thick} mm")
        print(f"  Holes: diameter={hole_diam} mm, positions=({hole_x:.1f},{hole_y_top}) and ({hole_x:.1f},{hole_y_bottom})")
        print(f"  Volume: {vol_final:.2f} mm³ (expected {expected_vol_final:.2f} mm³)")
        print(f"  Cylindrical faces: {n_cyl}, Planar faces: {n_plane}, Total faces: {n_total}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670454/gpt_generated.stl')
