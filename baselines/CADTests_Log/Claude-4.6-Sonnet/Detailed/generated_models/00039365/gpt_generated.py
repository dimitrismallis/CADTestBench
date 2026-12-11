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
        # Parallelogram vertices (in XY plane)
        p0 = (0.6147,   0.0)
        p1 = (1.500795, 0.0)
        p2 = (0.886095, 0.354438)
        p3 = (0.0,      0.354438)
    
        extrude_h = 0.425326
    
        # Square hole dimensions
        hole_w = 0.306589
        hole_h_dim = 0.25874
    
        # Centroid of parallelogram
        cx = (p0[0] + p1[0] + p2[0] + p3[0]) / 4.0
        cy = (p0[1] + p1[1] + p2[1] + p3[1]) / 4.0
    
        print(f"[Params] Parallelogram centroid: ({cx:.6f}, {cy:.6f})")
        print(f"[Params] Extrude height: {extrude_h}")
        print(f"[Params] Hole dimensions: {hole_w} x {hole_h_dim}")
    
        # --- Step 1: Build parallelogram profile and extrude ---
        result = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Area of parallelogram = base * perpendicular_height
        # base along x = 0.886095, height in y = 0.354438
        para_area = 0.886095 * 0.354438
        expected_vol = para_area * extrude_h
        print(f"[Step 1 - Parallelogram extrude] BoundingBox: x=[{bb.xmin:.4f},{bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"[Step 1 - Parallelogram extrude] BoundingBox: y=[{bb.ymin:.4f},{bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"[Step 1 - Parallelogram extrude] BoundingBox: z=[{bb.zmin:.4f},{bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        print(f"[Step 1 - Parallelogram extrude] Volume: {vol:.6f} (expected ~{expected_vol:.6f})")
        print(f"[Step 1 - Parallelogram extrude] Faces: {result.faces().size()}")
        print(f"[Step 1 - Parallelogram extrude] {'PASS' if abs(bb.zlen - extrude_h) < 0.001 else 'MISMATCH: z height wrong'}")
        print(f"[Step 1 - Parallelogram extrude] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.02 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Create the rectangular cutting tool centered at (cx, cy) ---
        # Build a box that spans the full height of the parallelogram, centered at (cx, cy, extrude_h/2)
        cutter = (
            cq.Workplane("XY")
            .box(hole_w, hole_h_dim, extrude_h * 3,  # extra tall to ensure full cut
                 centered=True)
            .translate((cx, cy, extrude_h / 2.0))
        )
    
        # --- Debug: Step 2 ---
        bb_cut = cutter.val().BoundingBox()
        print(f"[Step 2 - Cutter] BoundingBox: x=[{bb_cut.xmin:.4f},{bb_cut.xmax:.4f}]")
        print(f"[Step 2 - Cutter] BoundingBox: y=[{bb_cut.ymin:.4f},{bb_cut.ymax:.4f}]")
        print(f"[Step 2 - Cutter] BoundingBox: z=[{bb_cut.zmin:.4f},{bb_cut.zmax:.4f}]")
        expected_cx_min = cx - hole_w / 2
        expected_cx_max = cx + hole_w / 2
        expected_cy_min = cy - hole_h_dim / 2
        expected_cy_max = cy + hole_h_dim / 2
        print(f"[Step 2 - Cutter] Expected x: [{expected_cx_min:.4f}, {expected_cx_max:.4f}]")
        print(f"[Step 2 - Cutter] Expected y: [{expected_cy_min:.4f}, {expected_cy_max:.4f}]")
        print(f"[Step 2 - Cutter] {'PASS' if abs(bb_cut.xmin - expected_cx_min) < 0.001 else 'MISMATCH: cutter x wrong'}")
        print(f"[Step 2 - Cutter] {'PASS' if abs(bb_cut.ymin - expected_cy_min) < 0.001 else 'MISMATCH: cutter y wrong'}")
    
        # --- Step 3: Cut the hole using boolean subtraction ---
        result = result.cut(cutter)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        hole_area = hole_w * hole_h_dim
        expected_vol3 = (para_area - hole_area) * extrude_h
        print(f"[Step 3 - After cut] BoundingBox: x=[{bb3.xmin:.4f},{bb3.xmax:.4f}] xlen={bb3.xlen:.4f}")
        print(f"[Step 3 - After cut] BoundingBox: y=[{bb3.ymin:.4f},{bb3.ymax:.4f}] ylen={bb3.ylen:.4f}")
        print(f"[Step 3 - After cut] BoundingBox: z=[{bb3.zmin:.4f},{bb3.zmax:.4f}] zlen={bb3.zlen:.4f}")
        print(f"[Step 3 - After cut] Volume: {vol3:.6f} (expected ~{expected_vol3:.6f})")
        print(f"[Step 3 - After cut] Faces: {result.faces().size()}")
        print(f"[Step 3 - After cut] {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.02 else 'MISMATCH: volume after cut wrong'}")
    
        # Verify hole exists: center of hole should be outside solid
        hole_center_mid = (cx, cy, extrude_h / 2.0)
        is_inside_mid = result.val().isInside(hole_center_mid)
        print(f"[Step 3 - After cut] Point at hole center mid {hole_center_mid} isInside: {is_inside_mid} (expected: False)")
        print(f"[Step 3 - After cut] {'PASS' if not is_inside_mid else 'MISMATCH: hole center should be outside solid'}")
    
        # Verify hole at bottom (near z=0)
        hole_center_bot = (cx, cy, 0.01)
        is_inside_bot = result.val().isInside(hole_center_bot)
        print(f"[Step 3 - After cut] Point at hole center bottom {hole_center_bot} isInside: {is_inside_bot} (expected: False)")
        print(f"[Step 3 - After cut] {'PASS' if not is_inside_bot else 'MISMATCH: hole bottom should be outside solid'}")
    
        # Verify hole at top (near z=extrude_h)
        hole_center_top = (cx, cy, extrude_h - 0.01)
        is_inside_top = result.val().isInside(hole_center_top)
        print(f"[Step 3 - After cut] Point at hole center top {hole_center_top} isInside: {is_inside_top} (expected: False)")
        print(f"[Step 3 - After cut] {'PASS' if not is_inside_top else 'MISMATCH: hole top should be outside solid'}")
    
        # Verify a point in the solid body IS inside
        solid_point = (1.3, 0.1, extrude_h / 2.0)
        is_inside_solid = result.val().isInside(solid_point)
        print(f"[Step 3 - After cut] Point in solid {solid_point} isInside: {is_inside_solid} (expected: True)")
        print(f"[Step 3 - After cut] {'PASS' if is_inside_solid else 'MISMATCH: solid point should be inside'}")
    
        # Check facesIntersectedByLine: a line through the hole center should hit 0 solid faces
        # (the hole is empty space, so no solid faces are intersected along that path)
        faces_through_hole = result.val().facesIntersectedByLine((cx, cy, -1.0), (0, 0, 1))
        print(f"[Step 3 - After cut] Faces intersected by line through hole center: {len(faces_through_hole)} (expected: 0 - empty space)")
        print(f"[Step 3 - After cut] {'PASS' if len(faces_through_hole) == 0 else 'MISMATCH: line through hole should hit 0 faces'}")
    
        # A line through solid material (offset from hole) should hit top and bottom faces (2)
        # Pick a point clearly in the solid: x=1.3, y=0.1 (far from hole center)
        faces_through_solid = result.val().facesIntersectedByLine((1.3, 0.1, -1.0), (0, 0, 1))
        print(f"[Step 3 - After cut] Faces intersected by line through solid: {len(faces_through_solid)} (expected: 2)")
        print(f"[Step 3 - After cut] {'PASS' if len(faces_through_solid) == 2 else 'MISMATCH: line through solid should hit 2 faces'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_f.xmin - 0.0) < TOL, f"xmin: expected ~0.0, got {bb_f.xmin}"
        assert abs(bb_f.xmax - 1.500795) < TOL, f"xmax: expected ~1.500795, got {bb_f.xmax}"
        assert abs(bb_f.ymin - 0.0) < TOL, f"ymin: expected ~0.0, got {bb_f.ymin}"
        assert abs(bb_f.ymax - 0.354438) < TOL, f"ymax: expected ~0.354438, got {bb_f.ymax}"
        assert abs(bb_f.zmin - 0.0) < TOL, f"zmin: expected ~0.0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - extrude_h) < TOL, f"zmax: expected ~{extrude_h}, got {bb_f.zmax}"
    
        # Height check
        assert abs(bb_f.zlen - extrude_h) < TOL, f"Z height: expected {extrude_h}, got {bb_f.zlen}"
    
        # Volume check: parallelogram area minus hole area, times height
        para_area_check = 0.886095 * 0.354438
        hole_area_check = hole_w * hole_h_dim
        expected_vol_f = (para_area_check - hole_area_check) * extrude_h
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.02, \
            f"Volume: expected ~{expected_vol_f:.6f}, got {vol_f:.6f}"
    
        # Face count: parallelogram prism has 6 faces, rectangular hole adds 4 side faces = 10
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        # Hole existence: center of hole at multiple heights should be outside solid
        assert not result.val().isInside((cx, cy, extrude_h / 2.0)), \
            f"Hole center (mid) should be outside solid"
        assert not result.val().isInside((cx, cy, 0.01)), \
            f"Hole center (near bottom) should be outside solid"
        assert not result.val().isInside((cx, cy, extrude_h - 0.01)), \
            f"Hole center (near top) should be outside solid"
    
        # Solid point should be inside
        assert result.val().isInside((1.3, 0.1, extrude_h / 2.0)), \
            f"Solid point (1.3, 0.1, {extrude_h/2:.4f}) should be inside solid"
    
        # Through-hole verification: line through hole center hits 0 solid faces (empty space)
        faces_hole_check = result.val().facesIntersectedByLine((cx, cy, -1.0), (0, 0, 1))
        assert len(faces_hole_check) == 0, \
            f"Through-hole: line through hole center should intersect 0 solid faces, got {len(faces_hole_check)}"
    
        # Line through solid material hits exactly 2 faces (top and bottom)
        faces_solid_check = result.val().facesIntersectedByLine((1.3, 0.1, -1.0), (0, 0, 1))
        assert len(faces_solid_check) == 2, \
            f"Solid line check: expected 2 faces intersected, got {len(faces_solid_check)}"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Volume: {vol_f:.6f}")
        print(f"[Final] Faces: {face_count}")
        print(f"[Final] BBox: {bb_f.xlen:.4f} x {bb_f.ylen:.4f} x {bb_f.zlen:.4f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00039365/gpt_generated.stl')
