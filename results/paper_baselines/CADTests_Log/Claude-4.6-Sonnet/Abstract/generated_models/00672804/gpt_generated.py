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
        side      = 20.0   # square side length (mm)
        thickness =  2.0   # slight extrusion height (mm)
        hole_d    =  1.0   # very small hole diameter (mm)
        hole_r    =  hole_d / 2.0
    
        # ----------------------------------------------------------------
        # Step 1: Draw a square sketch and extrude it slightly
        # ----------------------------------------------------------------
        result = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side * side * thickness
        face_count = result.faces().size()
        print(f"[Step 1 - Square plate] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Square plate] Expected:    x={side:.3f}, y={side:.3f}, z={thickness:.3f}")
        print(f"[Step 1 - Square plate] Volume: {vol:.4f}  |  Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Square plate] Face count: {face_count}  (expected 6 for a plain box)")
        print(f"[Step 1 - Square plate] BBox check: {'PASS' if abs(bb.xlen-side)<0.01 and abs(bb.ylen-side)<0.01 and abs(bb.zlen-thickness)<0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Square plate] Volume check: {'PASS' if abs(vol-expected_vol)<0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Square plate] Face check: {'PASS' if face_count==6 else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Step 2: Create a very small hole in the center of the square
        # ----------------------------------------------------------------
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_d)          # centered on workplane origin = center of top face
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_r**2 * thickness
        expected_vol2 = expected_vol - hole_vol
        face_count2 = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        circ_edges  = result.edges("%Circle").size()
        print(f"\n[Step 2 - Center hole] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Center hole] Expected:    x={side:.3f}, y={side:.3f}, z={thickness:.3f}")
        print(f"[Step 2 - Center hole] Volume: {vol2:.6f}  |  Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Center hole] Face count: {face_count2}  (expected 7: 6 box faces + 1 cylinder)")
        print(f"[Step 2 - Center hole] Cylindrical faces: {cyl_faces}  (expected 1)")
        print(f"[Step 2 - Center hole] Circular edges: {circ_edges}  (expected 2: top + bottom rim)")
        print(f"[Step 2 - Center hole] BBox check: {'PASS' if abs(bb2.xlen-side)<0.01 and abs(bb2.ylen-side)<0.01 and abs(bb2.zlen-thickness)<0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Volume check: {'PASS' if abs(vol2-expected_vol2)<0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Cyl face check: {'PASS' if cyl_faces==1 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Circ edge check: {'PASS' if circ_edges==2 else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Verify hole is truly at center (0, 0) by checking that the
        # center of the cylindrical face is at x=0, y=0
        # ----------------------------------------------------------------
        cyl_face_center = result.faces("%Cylinder").val().Center()
        print(f"\n[Step 2 - Hole center] Cylindrical face center: "
              f"x={cyl_face_center.x:.4f}, y={cyl_face_center.y:.4f}, z={cyl_face_center.z:.4f}")
        print(f"[Step 2 - Hole center] Expected center: x=0.0, y=0.0, z={thickness/2:.4f}")
        print(f"[Step 2 - Hole center] Center check: "
              f"{'PASS' if abs(cyl_face_center.x)<0.01 and abs(cyl_face_center.y)<0.01 else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Final object verification
        # ----------------------------------------------------------------
        TOL = 0.01
    
        # Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - side) < TOL,      f"X size: expected {side}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - side) < TOL,      f"Y size: expected {side}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - thickness) < TOL, f"Z size: expected {thickness}, got {bb_f.zlen:.4f}"
    
        # Volume
        vol_f = result.val().Volume()
        hole_vol_f = math.pi * hole_r**2 * thickness
        expected_vol_f = side * side * thickness - hole_vol_f
        assert abs(vol_f - expected_vol_f) < TOL, (
            f"Volume: expected {expected_vol_f:.6f}, got {vol_f:.6f}"
        )
    
        # Face counts
        assert result.faces().size() == 7, (
            f"Total faces: expected 7, got {result.faces().size()}"
        )
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        )
    
        # Circular edges (top and bottom rim of hole)
        assert result.edges("%Circle").size() == 2, (
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
        )
    
        # Hole is centered at (0, 0)
        cyl_c = result.faces("%Cylinder").val().Center()
        assert abs(cyl_c.x) < TOL, f"Hole center X: expected 0, got {cyl_c.x:.4f}"
        assert abs(cyl_c.y) < TOL, f"Hole center Y: expected 0, got {cyl_c.y:.4f}"
    
        # Hole goes all the way through (check via facesIntersectedByLine)
        solid = result.val()
        intersected = solid.facesIntersectedByLine((0, 0, -1), (0, 0, 1))
        print(f"\n[Final] Faces intersected by vertical line through center: {len(intersected)}")
        # A through-hole means the line passes through the cylindrical wall only,
        # not through any solid cap — so 0 planar faces should block the center axis
        assert len(intersected) == 0, (
            f"Through-hole check: expected 0 blocking faces at center axis, got {len(intersected)}"
        )
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672804/gpt_generated.stl')
