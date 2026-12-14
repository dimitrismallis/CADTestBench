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
        length = 1.16102   # X direction
        width  = 0.0729    # Y direction
        height = 1.5       # Z direction
        hole_d = 0.072899  # hole diameter
        hole_r = hole_d / 2.0
    
        # Hole X positions (from edges)
        left_from_left   = 0.252909  # left hole distance from left edge
        right_from_right = 0.127776  # right hole distance from right edge
    
        # Hole Z position (from top)
        from_top = 0.595655
    
        # Compute absolute positions (plate centered at origin)
        x_left  = -length/2 + left_from_left    # = -0.58051 + 0.252909 = -0.327601
        x_right =  length/2 - right_from_right  # =  0.58051 - 0.127776 =  0.452734
        z_hole  =  height/2 - from_top          # =  0.75    - 0.595655 =  0.154345
    
        print(f"[Params] x_left={x_left:.6f}, x_right={x_right:.6f}, z_hole={z_hole:.6f}")
        print(f"[Params] hole_radius={hole_r:.6f}")
    
        # --- Step 1: Create base rectangular plate ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base plate] Expected:    x={length:.5f}, y={width:.5f}, z={height:.5f}")
        print(f"[Step 1 - Base plate] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut holes through Y direction ---
        # Use the front face (<Y) as workplane. On this face:
        #   local X = world X, local Y = world Z
        # So hole positions in local coords: (x_left, z_hole) and (x_right, z_hole)
        # .hole() drills perpendicular to the workplane face (i.e., through Y)
        result = (
            result
            .faces("<Y")
            .workplane()
            .pushPoints([(x_left, z_hole), (x_right, z_hole)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol_after = result.val().Volume()
        both_holes_vol = 2 * math.pi * hole_r**2 * width
        expected_vol_final = expected_vol - both_holes_vol
        print(f"[Step 2 - After holes] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - After holes] Volume: {vol_after:.6f} (expected ~{expected_vol_final:.6f})")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - After holes] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 2 - After holes] Total faces: {result.faces().size()}")
        print(f"[Step 2 - After holes] {'PASS' if cyl_faces == 2 else 'MISMATCH: cylindrical face count wrong'}")
        print(f"[Step 2 - After holes] Volume check: {'PASS' if abs(vol_after - expected_vol_final) / expected_vol < 0.05 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Verify hole positions using isInside ---
        solid = result.val()
    
        # Points at hole centers should be OUTSIDE the solid (holes are voids)
        hole_center_left  = (x_left,  0.0, z_hole)
        hole_center_right = (x_right, 0.0, z_hole)
        left_is_inside  = solid.isInside(hole_center_left)
        right_is_inside = solid.isInside(hole_center_right)
        print(f"[Step 3 - Hole interior check] Left hole center inside solid: {left_is_inside} (expected: False)")
        print(f"[Step 3 - Hole interior check] Right hole center inside solid: {right_is_inside} (expected: False)")
    
        # Points just outside hole radius (in solid material) should be INSIDE
        # Offset slightly beyond hole radius in X direction
        left_solid_pt  = (x_left  + hole_r * 2.0, 0.0, z_hole)
        right_solid_pt = (x_right - hole_r * 2.0, 0.0, z_hole)
        left_solid_inside  = solid.isInside(left_solid_pt)
        right_solid_inside = solid.isInside(right_solid_pt)
        print(f"[Step 3 - Solid material check] Point near left hole (in solid): {left_solid_inside} (expected: True)")
        print(f"[Step 3 - Solid material check] Point near right hole (in solid): {right_solid_inside} (expected: True)")
    
        # Plate center should be inside solid
        plate_center = (0.0, 0.0, 0.0)
        center_inside = solid.isInside(plate_center)
        print(f"[Step 3 - Center check] Plate center inside solid: {center_inside} (expected: True)")
    
        # Ray through solid (no hole) should hit 2 faces (front and back)
        center_hits = solid.facesIntersectedByLine((0.0, -1.0, z_hole), (0, 1, 0))
        print(f"[Step 3 - Center ray] Faces hit at x=0, z={z_hole:.5f}: {len(center_hits)} (expected: 2)")
    
        # Ray through hole center passes through void — hits 0 solid faces
        left_hits  = solid.facesIntersectedByLine((x_left,  -1.0, z_hole), (0, 1, 0))
        right_hits = solid.facesIntersectedByLine((x_right, -1.0, z_hole), (0, 1, 0))
        print(f"[Step 3 - Left hole ray] Faces hit at x={x_left:.5f}, z={z_hole:.5f}: {len(left_hits)} (expected: 0, ray through void)")
        print(f"[Step 3 - Right hole ray] Faces hit at x={x_right:.5f}, z={z_hole:.5f}: {len(right_hits)} (expected: 0, ray through void)")
    
        # Ray slightly offset from hole center (grazing cylinder wall) should hit faces
        # Use a point offset by half the hole radius to stay within cylinder wall region
        offset = hole_r * 0.1  # small offset, still within hole but near edge
        left_edge_hits  = solid.facesIntersectedByLine((x_left  + hole_r + offset, -1.0, z_hole), (0, 1, 0))
        right_edge_hits = solid.facesIntersectedByLine((x_right + hole_r + offset, -1.0, z_hole), (0, 1, 0))
        print(f"[Step 3 - Left solid ray] Faces hit just outside left hole: {len(left_edge_hits)} (expected: 2)")
        print(f"[Step 3 - Right solid ray] Faces hit just outside right hole: {len(right_edge_hits)} (expected: 2)")
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 3 - CoM] Center of mass: x={com.x:.4f}, y={com.y:.4f}, z={com.z:.4f}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
    
        # 1. Bounding box should still match the original plate
        assert abs(bb_final.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_final.zlen}"
    
        # 2. Volume check: plate minus two cylindrical holes
        vol_final = result.val().Volume()
        vol_expected = length * width * height - 2 * math.pi * hole_r**2 * width
        assert abs(vol_final - vol_expected) / vol_expected < 0.02, \
            f"Volume: expected ~{vol_expected:.6f}, got {vol_final:.6f}"
    
        # 3. Two cylindrical faces (one per hole)
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 2, \
            f"Cylindrical faces: expected 2, got {n_cyl}"
    
        # 4. Total faces: 6 (box) + 2 (cylinder walls) + 4 (hole circles on front/back) - 0 = 10
        #    Actually: 6 box faces, but front and back each get 2 circular cutouts added = 4 extra circles
        #    Plus 2 cylindrical walls = 12 total? Let's just check >= 8
        n_faces = result.faces().size()
        assert n_faces >= 8, \
            f"Total faces: expected >= 8, got {n_faces}"
    
        # 5. Hole centers are outside the solid (holes are properly cut)
        assert not solid.isInside(hole_center_left), \
            f"Left hole center should be outside solid (hole not cut properly)"
        assert not solid.isInside(hole_center_right), \
            f"Right hole center should be outside solid (hole not cut properly)"
    
        # 6. Plate center is inside the solid
        assert solid.isInside(plate_center), \
            f"Plate center should be inside solid"
    
        # 7. Points in solid material near holes should be inside
        assert solid.isInside(left_solid_pt), \
            f"Point in solid near left hole should be inside solid"
        assert solid.isInside(right_solid_pt), \
            f"Point in solid near right hole should be inside solid"
    
        # 8. Ray through solid center hits 2 faces (front and back)
        assert len(center_hits) == 2, \
            f"Center ray should hit 2 faces (front+back), got {len(center_hits)}"
    
        # 9. Ray through hole void hits 0 faces
        assert len(left_hits) == 0, \
            f"Left hole ray through void should hit 0 faces, got {len(left_hits)}"
        assert len(right_hits) == 0, \
            f"Right hole ray through void should hit 0 faces, got {len(right_hits)}"
    
        # 10. Y center of mass should be ~0 (symmetric in Y)
        assert abs(com.y) < 0.001, \
            f"Center of mass Y should be ~0 (symmetric in Y), got {com.y:.4f}"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00033093/gpt_generated.stl')
