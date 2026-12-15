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
        length = 0.875
        width = 0.15
        height = 1.5
        fillet_r = 0.25
        hole_dia = 0.3
        hole_r = hole_dia / 2.0  # 0.15
        padding = -0.639071
    
        # Hole positions:
        hole_x_offset = (length + padding) / 2.0  # (0.875 - 0.639071)/2 = 0.117965
        hole_z = height + padding                  # 1.5 - 0.639071 = 0.860929
    
        half_l = length / 2.0   # 0.4375
        half_w = width / 2.0    # 0.075
    
        # Effective fillet radius capped by half_width (fillet_r=0.25 > half_w=0.075)
        eff_r = min(fillet_r, half_w)  # 0.075
    
        print(f"[Params] length={length}, width={width}, height={height}")
        print(f"[Params] fillet_r={fillet_r}, eff_r={eff_r}, hole_dia={hole_dia}")
        print(f"[Params] padding={padding}")
        print(f"[Params] hole_x_offset=±{hole_x_offset:.6f}, hole_z={hole_z:.6f}")
    
        # --- Step 1: Create base box ---
        result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        base_rect_vol = result.val().Volume()
        face_count = result.faces().size()
        print(f"[Step 1 - Box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Box] Volume: {base_rect_vol:.6f} (expected: {length*width*height:.6f})")
        print(f"[Step 1 - Box] Face count: {face_count} (expected: 6)")
        print(f"[Step 1 - Box] Z: {bb.zmin:.4f} to {bb.zmax:.4f}")
        print(f"[Step 1 - Box] Y: {bb.ymin:.4f} to {bb.ymax:.4f}")
        x_ok = abs(bb.xlen - length) < 0.01
        y_ok = abs(bb.ylen - width) < 0.01
        z_ok = abs(bb.zlen - height) < 0.01
        print(f"[Step 1 - Box] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH'}")
    
        # --- Step 2: Fillet the two vertical edges on the +Y side ---
        # Select edges of the +Y face that are parallel to Z, then fillet them
        result = (
            result
            .faces(">Y")
            .edges("|Z")
            .fillet(eff_r)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        base_vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_faces_after_fillet = result.faces("%Cylinder").size()
        print(f"[Step 2 - Fillet] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Fillet] Volume: {base_vol:.6f}")
        print(f"[Step 2 - Fillet] Face count: {face_count}")
        print(f"[Step 2 - Fillet] Cylindrical faces: {cyl_faces_after_fillet} (expected: 2 from rounded corners)")
        print(f"[Step 2 - Fillet] Y extent: {bb.ymin:.4f} to {bb.ymax:.4f}")
        print(f"[Step 2 - Fillet] {'PASS' if cyl_faces_after_fillet == 2 else 'MISMATCH: fillet cyl face count wrong'}")
    
        # --- Step 3: Add two circular holes on the +Y face (rounded corner side) ---
        # On the +Y face workplane: local X = global X, local Y = global Z
        # Workplane origin at center of +Y face: (0, half_w, height/2)
        # local_y = global_z - height/2
        local_y_hole = hole_z - height / 2.0  # 0.860929 - 0.75 = 0.110929
    
        print(f"[Step 3 - Holes] Hole local coords on +Y face: (±{hole_x_offset:.6f}, {local_y_hole:.6f})")
        print(f"[Step 3 - Holes] Hole global Z: {hole_z:.6f}, within [0, {height}]: {'YES' if 0 < hole_z < height else 'NO'}")
        print(f"[Step 3 - Holes] Hole x_offset: ±{hole_x_offset:.6f}, within [±{half_l:.4f}]: {'YES' if abs(hole_x_offset) < half_l else 'NO'}")
    
        result = (
            result
            .faces(">Y")
            .workplane()
            .pushPoints([(hole_x_offset, local_y_hole),
                         (-hole_x_offset, local_y_hole)])
            .hole(hole_dia)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        final_vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        vol_removed = base_vol - final_vol
        full_cyl_vol = 2 * math.pi * (hole_r ** 2) * width
        print(f"[Step 3 - Holes] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 3 - Holes] Volume: {final_vol:.6f}")
        print(f"[Step 3 - Holes] Volume removed by holes: {vol_removed:.6f}")
        print(f"[Step 3 - Holes] Face count: {face_count}")
        print(f"[Step 3 - Holes] Cylindrical faces total: {cyl_faces}")
        print(f"[Step 3 - Holes] Cylindrical faces from fillet: {cyl_faces_after_fillet}")
        print(f"[Step 3 - Holes] Cylindrical faces added by holes: {cyl_faces - cyl_faces_after_fillet}")
        print(f"[Step 3 - Holes] Full cylinder vol: {full_cyl_vol:.6f}, vol removed: {vol_removed:.6f}")
        print(f"[Step 3 - Holes] Vol removed > 0: {'PASS' if vol_removed > 0 else 'MISMATCH'}")
        holes_added_cyl = cyl_faces - cyl_faces_after_fillet
        print(f"[Step 3 - Holes] Holes added >= 2 cyl faces: {'PASS' if holes_added_cyl >= 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.05
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, \
            f"X extent: expected ~{length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y extent: expected ~{width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z extent: expected ~{height}, got {bb.zlen:.4f}"
    
        # Fillet produced exactly 2 cylindrical faces before holes
        assert cyl_faces_after_fillet == 2, \
            f"Fillet cylindrical faces: expected 2, got {cyl_faces_after_fillet}"
    
        # Cylindrical faces after holes: at least 2 corners + at least 2 from holes
        # Exact count may vary due to intersection topology
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 4, \
            f"Cylindrical faces: expected >= 4 (2 corners + 2 holes), got {cyl_count}"
    
        # Holes added at least 2 cylindrical faces
        holes_cyl_added = cyl_count - cyl_faces_after_fillet
        assert holes_cyl_added >= 2, \
            f"Holes should add >= 2 cylindrical faces, added {holes_cyl_added}"
    
        # Volume checks
        actual_vol = result.val().Volume()
        vol_removed_final = base_vol - actual_vol
        print(f"[Final] base_vol={base_vol:.6f}, vol_removed={vol_removed_final:.6f}, actual_vol={actual_vol:.6f}")
    
        assert vol_removed_final > 0, \
            f"Volume removed by holes should be positive, got {vol_removed_final:.6f}"
        assert actual_vol < base_vol, \
            f"Final vol ({actual_vol:.6f}) should be < base vol after fillet ({base_vol:.6f})"
        assert actual_vol > base_vol * 0.5, \
            f"Final vol ({actual_vol:.6f}) should be > 50% of base vol ({base_vol:.6f})"
    
        # Check holes exist: points at hole centers (mid-Y) should be outside the solid
        solid = result.val()
        y_mid = (bb.ymin + bb.ymax) / 2.0
        pt1_in_hole = (hole_x_offset, y_mid, hole_z)
        pt2_in_hole = (-hole_x_offset, y_mid, hole_z)
        assert not solid.isInside(pt1_in_hole), \
            f"Point {pt1_in_hole} should be in hole (not inside solid)"
        assert not solid.isInside(pt2_in_hole), \
            f"Point {pt2_in_hole} should be in hole (not inside solid)"
    
        # Check that a point well inside the solid IS inside
        pt_solid = (0.0, 0.0, height / 2.0)
        assert solid.isInside(pt_solid), \
            f"Point {pt_solid} should be inside the solid"
    
        # Check that the bottom corners are NOT rounded (only +Y corners are filleted)
        neg_y_cyl = result.faces("<Y").edges("%Circle").size()
        print(f"[Final] Circular edges on -Y face: {neg_y_cyl} (expected: 0 - no rounding on -Y side)")
        assert neg_y_cyl == 0, \
            f"Bottom (-Y) face should have no circular edges, got {neg_y_cyl}"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00986712/gpt_generated.stl')
