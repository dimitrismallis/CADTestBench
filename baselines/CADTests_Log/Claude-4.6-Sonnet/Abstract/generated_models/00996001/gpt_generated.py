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
        W = 60.0          # total width
        H = 40.0          # total height
        h = 5.0           # horizontal section thickness
        col_w = 2 * h     # column width = 10 mm (twice horizontal thickness)
        col_h = H - h     # column height = 35 mm
        D = 30.0          # extrusion depth
        hole_d = 8.0      # hole diameter
    
        inner_w = W - 2 * col_w   # 40 mm (gap between columns)
        inner_h = col_h            # 35 mm (height of inner cutout)
    
        # U-shape area = total rect - inner cutout
        u_area = W * H - inner_w * inner_h  # 60*40 - 40*35 = 2400 - 1400 = 1000
    
        print(f"[Params] W={W}, H={H}, h={h}, col_w={col_w}, col_h={col_h}, D={D}")
        print(f"[Params] inner_w={inner_w}, inner_h={inner_h}, u_area={u_area}")
        print(f"[Params] Expected volume (no hole): {u_area * D:.2f}")
    
        # --- Step 1: Draw U-shape as a closed 2D profile in XY plane ---
        # Profile: x=width (-W/2 to W/2), y=height (0 to H)
        # Horizontal bar: y=0 to y=h, full width
        # Left column:  x=-W/2 to x=-(W/2-col_w), y=h to y=H
        # Right column: x=(W/2-col_w) to x=W/2,   y=h to y=H
        # Inner cutout: x=-(W/2-col_w) to x=(W/2-col_w), y=h to y=H (open top)
    
        pts = [
            (-W/2,           0),   # 0: bottom-left outer
            ( W/2,           0),   # 1: bottom-right outer
            ( W/2,           H),   # 2: top-right outer
            ( W/2 - col_w,   H),   # 3: top-right inner
            ( W/2 - col_w,   h),   # 4: inner-right, top of horizontal bar
            (-(W/2 - col_w), h),   # 5: inner-left, top of horizontal bar
            (-(W/2 - col_w), H),   # 6: top-left inner
            (-W/2,           H),   # 7: top-left outer
        ]
    
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_size = result.size()
        print(f"[Step 1 - U-shape wire] Stack size: {wire_size}")
        print(f"[Step 1 - U-shape wire] Expected: 1 wire on stack")
        print(f"[Step 1 - U-shape wire] {'PASS' if wire_size == 1 else 'MISMATCH: unexpected stack size'}")
    
        # --- Step 2: Extrude the U-shape in +Z direction ---
        result = result.extrude(D)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = u_area * D  # 1000 * 30 = 30000
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BBox: x={W:.2f}, y={H:.2f}, z={D:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 10 for 8-vertex U-shape extrusion)")
        print(f"[Step 2 - Extrude] BBox {'PASS' if abs(bb.xlen-W)<0.1 and abs(bb.ylen-H)<0.1 and abs(bb.zlen-D)<0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 1.0 else 'MISMATCH'}")
    
        # --- Step 3: Add circular hole through the horizontal surface ---
        # The horizontal bar bottom face is at y=0 (global), normal = -Y.
        # After extrusion, the solid spans z=0 to z=D=30.
        # We need the hole centered at x=0, z=D/2=15 (center of the bar in depth).
        #
        # Use centerOption="CenterOfMass" so the workplane origin lands at the
        # center of mass of the bottom face: (x=0, y=0, z=D/2=15).
        # Then .hole(hole_d, h) drills depth h=5 into the solid in +Y direction.
    
        result = (
            result
            .faces("<Y")                              # bottom face of horizontal bar (y=0)
            .workplane(centerOption="CenterOfMass")   # origin at face center of mass: (0, 0, 15)
            .hole(hole_d, h)                          # drill hole: diameter=8, depth=5 (through bar)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_vol = math.pi * (hole_d / 2) ** 2 * h   # π * 4² * 5 = 251.33
        expected_vol_with_hole = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Hole] Volume: {vol:.2f}, Expected: {expected_vol_with_hole:.2f}")
        print(f"[Step 3 - Hole] Hole volume removed: {expected_vol - vol:.2f}, Expected hole vol: {hole_vol:.2f}")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 3 - Hole] Volume {'PASS' if abs(vol - expected_vol_with_hole) < 2.0 else 'MISMATCH'}")
        print(f"[Step 3 - Hole] Cylinder faces {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        if cyl_faces >= 1:
            cyl_center = result.faces("%Cylinder").val().Center()
            print(f"[Step 3 - Hole] Cylinder face center: ({cyl_center.x:.2f}, {cyl_center.y:.2f}, {cyl_center.z:.2f})")
            print(f"[Step 3 - Hole] Expected center: (0.00, {h/2:.2f}, {D/2:.2f})")
            print(f"[Step 3 - Hole] Center {'PASS' if abs(cyl_center.x)<0.5 and abs(cyl_center.y-h/2)<0.5 and abs(cyl_center.z-D/2)<0.5 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - W) < TOL, \
            f"X extent: expected {W}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - H) < TOL, \
            f"Y extent: expected {H}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - D) < TOL, \
            f"Z extent: expected {D}, got {bb.zlen:.3f}"
    
        # Volume: U-shape volume minus cylindrical hole through horizontal bar
        vol = result.val().Volume()
        hole_vol = math.pi * (hole_d / 2) ** 2 * h
        expected_vol_final = u_area * D - hole_vol
        assert abs(vol - expected_vol_final) < 2.0, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol:.2f}"
    
        # Cylindrical face count (the hole wall)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 1, \
            f"Cylindrical faces: expected 1, got {cyl_count}"
    
        # Hole center: should be at x=0, y=h/2, z=D/2
        cyl_face = result.faces("%Cylinder").val()
        cyl_center = cyl_face.Center()
        print(f"[Final] Cylinder face center: ({cyl_center.x:.2f}, {cyl_center.y:.2f}, {cyl_center.z:.2f})")
        assert abs(cyl_center.x) < TOL, \
            f"Hole center X: expected 0, got {cyl_center.x:.3f}"
        assert abs(cyl_center.y - h / 2) < TOL, \
            f"Hole center Y: expected {h/2:.2f}, got {cyl_center.y:.3f}"
        assert abs(cyl_center.z - D / 2) < TOL, \
            f"Hole center Z: expected {D/2:.2f}, got {cyl_center.z:.3f}"
    
        # Total face count: 10 (U-shape extrusion) + 1 cylinder + 2 circles = 13
        total_faces = result.faces().size()
        print(f"[Final] Total faces: {total_faces}")
        assert total_faces >= 10, \
            f"Total faces: expected >= 10, got {total_faces}"
    
        # Verify hole: point at center of hole should NOT be inside solid
        hole_center_point = (0, h / 2, D / 2)
        is_inside = result.val().isInside(hole_center_point)
        assert not is_inside, \
            f"Point at hole center {hole_center_point} should NOT be inside solid, got isInside={is_inside}"
    
        # Verify horizontal bar material away from hole IS inside solid
        bar_point = (W / 4, h / 2, D / 2)
        is_bar_inside = result.val().isInside(bar_point)
        assert is_bar_inside, \
            f"Point in horizontal bar {bar_point} should be inside solid, got isInside={is_bar_inside}"
    
        # Verify column material IS inside solid
        col_point = (-W / 2 + col_w / 2, H / 2 + h, D / 2)
        is_col_inside = result.val().isInside(col_point)
        assert is_col_inside, \
            f"Point in left column {col_point} should be inside solid, got isInside={is_col_inside}"
    
        # Verify inner gap (between columns, above bar) is NOT inside solid
        gap_point = (0, H / 2 + h, D / 2)
        is_gap_inside = result.val().isInside(gap_point)
        assert not is_gap_inside, \
            f"Point in inner gap {gap_point} should NOT be inside solid, got isInside={is_gap_inside}"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00996001/gpt_generated.stl')
