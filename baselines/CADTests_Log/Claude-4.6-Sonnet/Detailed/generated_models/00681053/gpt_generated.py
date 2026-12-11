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
        # Parameters
        page_length = 0.46077   # length of each page (from spine to outer edge)
        page_width  = 0.75      # width of book (spine length, Y direction)
        page_height = 0.048077  # thickness of each page
    
        # Build the open book by extruding a cross-sectional profile along Y.
        # The cross-section (in XZ plane) shows two pages meeting at the spine.
        # 
        # Dihedral angle = 120° (obtuse), so each page is 60° from horizontal.
        # 
        # For each page, the cross-section is a parallelogram:
        # - Page direction vector (unit): along the page surface
        # - Thickness direction (unit): perpendicular to page, pointing outward
        #
        # Page 1 (left side): tilted at angle_from_horiz=60° above horizontal, going left
        #   page_dir = (-cos60°, sin60°) = (-0.5, 0.866) in (X, Z)
        #   thickness_dir = perpendicular, pointing away from book interior
        #   = rotate page_dir by -90°: (sin60°, cos60°) = (0.866, 0.5) ... pointing right+up
        #   But we want thickness pointing LEFT+UP (away from book center)
        #   = rotate page_dir by +90°: (-sin60°, -cos60°) = (-0.866, -0.5) ... pointing left+down
        #   Hmm, need to think about which side is "outside"
        #
        # Let me define clearly:
        # Spine is at origin (0,0) in XZ cross-section
        # Page 1 goes upper-left: direction = (-cos60°, sin60°) = (-0.5, 0.866)
        # Page 2 goes upper-right: direction = (cos60°, sin60°) = (0.5, 0.866)
        # 
        # For page 1, the "outside" of the page (away from book interior) is to the LEFT
        # Thickness direction for page 1 = rotate page_dir1 by +90° (CCW):
        #   page_dir1 = (-0.5, 0.866), rotate +90°: (-0.866, -0.5) — this points down-left
        # That's the outward normal for page 1 (away from the book's interior which is to the right)
        # 
        # Actually for an open book lying flat-ish, the pages go upward from the spine.
        # Let me reconsider: spine at bottom, pages spread upward.
    
        angle_deg = 60.0  # angle each page makes with horizontal
        angle_rad = math.radians(angle_deg)
    
        # Page directions (unit vectors in XZ plane):
        # Page 1: goes upper-left from spine
        p1_dx = -math.cos(angle_rad)  # -0.5
        p1_dz =  math.sin(angle_rad)  # +0.866
    
        # Page 2: goes upper-right from spine  
        p2_dx =  math.cos(angle_rad)  # +0.5
        p2_dz =  math.sin(angle_rad)  # +0.866
    
        # Thickness direction (perpendicular to page, pointing outward/away from book interior):
        # For page 1 (going upper-left), outward is to the left of the page direction
        # Rotate page_dir1 by +90° (CCW): (-p1_dz, p1_dx) = (-0.866, -0.5) — points down-left ✓
        t1_dx = -p1_dz  # -0.866
        t1_dz =  p1_dx  # -0.5
    
        # For page 2 (going upper-right), outward is to the right of the page direction
        # Rotate page_dir2 by -90° (CW): (p2_dz, -p2_dx) = (0.866, -0.5) — points down-right ✓
        t2_dx =  p2_dz  # +0.866
        t2_dz = -p2_dx  # -0.5
    
        # Cross-section polygon for page 1 (parallelogram, CCW winding):
        # Spine inner corner: (0, 0)
        # Outer inner corner: spine + page_length * page_dir1
        # Outer outer corner: spine + page_length * page_dir1 + page_height * thickness_dir1
        # Spine outer corner: spine + page_height * thickness_dir1
    
        # Page 1 corners (in XZ):
        p1_A = (0.0, 0.0)
        p1_B = (p1_A[0] + page_length * p1_dx, p1_A[1] + page_length * p1_dz)
        p1_C = (p1_B[0] + page_height * t1_dx, p1_B[1] + page_height * t1_dz)
        p1_D = (p1_A[0] + page_height * t1_dx, p1_A[1] + page_height * t1_dz)
    
        # Page 2 corners (in XZ):
        p2_A = (0.0, 0.0)
        p2_B = (p2_A[0] + page_length * p2_dx, p2_A[1] + page_length * p2_dz)
        p2_C = (p2_B[0] + page_height * t2_dx, p2_B[1] + page_height * t2_dz)
        p2_D = (p2_A[0] + page_height * t2_dx, p2_A[1] + page_height * t2_dz)
    
        print(f"[Step 0 - Geometry] Page 1 corners (XZ): A={p1_A}, B={p1_B}, C={p1_C}, D={p1_D}")
        print(f"[Step 0 - Geometry] Page 2 corners (XZ): A={p2_A}, B={p2_B}, C={p2_C}, D={p2_D}")
        print(f"[Step 0 - Geometry] Page 1 length check: {math.sqrt((p1_B[0]-p1_A[0])**2+(p1_B[1]-p1_A[1])**2):.5f} (expected {page_length:.5f})")
        print(f"[Step 0 - Geometry] Page 1 thickness check: {math.sqrt((p1_D[0]-p1_A[0])**2+(p1_D[1]-p1_A[1])**2):.5f} (expected {page_height:.5f})")
    
        # --- Step 1: Build Page 1 cross-section and extrude ---
        # Work in XZ plane (use "XZ" workplane), extrude along Y
        # CadQuery XZ workplane: X is horizontal, Z is up, extrude goes in Y direction
        # But our cross-section is in XZ, so we draw in XZ plane and extrude in Y
    
        # Draw page 1 as a closed polygon in XZ plane
        # Points are (x, z) in the XZ workplane
        page1 = (
            cq.Workplane("XZ")
            .moveTo(p1_A[0], p1_A[1])
            .lineTo(p1_B[0], p1_B[1])
            .lineTo(p1_C[0], p1_C[1])
            .lineTo(p1_D[0], p1_D[1])
            .close()
            .extrude(page_width / 2, both=True)  # extrude symmetrically in Y
        )
    
        # --- Debug: Step 1 ---
        bb1 = page1.val().BoundingBox()
        print(f"[Step 1 - Page 1] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Page 1] xmin={bb1.xmin:.5f}, xmax={bb1.xmax:.5f}")
        print(f"[Step 1 - Page 1] zmin={bb1.zmin:.5f}, zmax={bb1.zmax:.5f}")
        vol1 = page1.val().Volume()
        print(f"[Step 1 - Page 1] Volume: {vol1:.6f}, Expected: {page_length * page_width * page_height:.6f}")
        print(f"[Step 1 - Page 1] Faces: {page1.faces().size()}")
        print(f"[Step 1 - Page 1] {'PASS' if abs(bb1.ylen - page_width) < 0.001 else 'MISMATCH Y'}")
    
        # --- Step 2: Build Page 2 cross-section and extrude ---
        page2 = (
            cq.Workplane("XZ")
            .moveTo(p2_A[0], p2_A[1])
            .lineTo(p2_B[0], p2_B[1])
            .lineTo(p2_C[0], p2_C[1])
            .lineTo(p2_D[0], p2_D[1])
            .close()
            .extrude(page_width / 2, both=True)
        )
    
        # --- Debug: Step 2 ---
        bb2 = page2.val().BoundingBox()
        print(f"[Step 2 - Page 2] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Page 2] xmin={bb2.xmin:.5f}, xmax={bb2.xmax:.5f}")
        print(f"[Step 2 - Page 2] zmin={bb2.zmin:.5f}, zmax={bb2.zmax:.5f}")
        vol2 = page2.val().Volume()
        print(f"[Step 2 - Page 2] Volume: {vol2:.6f}, Expected: {page_length * page_width * page_height:.6f}")
        print(f"[Step 2 - Page 2] Faces: {page2.faces().size()}")
    
        # Check symmetry: page2 should be mirror of page1 about X=0
        sym_x = abs(bb1.xmin + bb2.xmax) < 0.001 and abs(bb1.xmax + bb2.xmin) < 0.001
        print(f"[Step 2 - Symmetry] page1 x:[{bb1.xmin:.4f},{bb1.xmax:.4f}], page2 x:[{bb2.xmin:.4f},{bb2.xmax:.4f}]")
        print(f"[Step 2 - Symmetry] {'PASS' if sym_x else 'MISMATCH (not symmetric)'}")
    
        # --- Step 3: Union the two pages ---
        result = page1.union(page2)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = page_length * page_width * page_height
        expected_union_vol = 2 * expected_vol
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 3 - Union] xmin={bb.xmin:.5f}, xmax={bb.xmax:.5f}")
        print(f"[Step 3 - Union] zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f}")
        print(f"[Step 3 - Union] Volume: {vol:.6f}")
        print(f"[Step 3 - Union] Expected volume: {expected_union_vol:.6f}")
        print(f"[Step 3 - Union] Volume ratio: {vol/expected_union_vol:.4f} (should be ~1.0)")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] {'PASS' if abs(vol - expected_union_vol)/expected_union_vol < 0.05 else 'MISMATCH volume'}")
    
        # --- Step 4: Verify spine and symmetry ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 4 - Center of mass] {com}")
        print(f"[Step 4 - Symmetry X] xmin+xmax={bb.xmin+bb.xmax:.5f} (should be ~0)")
        print(f"[Step 4 - Spine] Spine at x=0, z=0: zmax={bb.zmax:.5f} (pages go upward)")
        print(f"[Step 4 - Y extent] {bb.ylen:.5f} (expected {page_width:.5f})")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Y dimension should equal page_width (spine length)
        assert abs(bb_final.ylen - page_width) < TOL, \
            f"Y (spine length): expected {page_width}, got {bb_final.ylen}"
    
        # Volume should be approximately 2 * single page volume
        expected_total_vol = 2 * page_length * page_width * page_height
        assert abs(vol_final - expected_total_vol) / expected_total_vol < 0.05, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {vol_final:.6f}"
    
        # The model should be symmetric about X=0
        assert abs(bb_final.xmin + bb_final.xmax) < TOL, \
            f"X symmetry: xmin+xmax should be ~0, got {bb_final.xmin + bb_final.xmax}"
    
        # Both pages extend outward
        assert bb_final.xmin < -TOL, \
            f"xmin should be negative (page 1 extends left), got {bb_final.xmin}"
        assert bb_final.xmax > TOL, \
            f"xmax should be positive (page 2 extends right), got {bb_final.xmax}"
    
        # Pages go upward from spine (z > 0)
        assert bb_final.zmax > TOL, \
            f"zmax should be positive (pages go upward), got {bb_final.zmax}"
    
        # Center of mass X should be ~0 (symmetric model)
        com_final = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: {com_final}")
        assert abs(com_final.x) < TOL, \
            f"Center of mass X should be ~0 (symmetric), got {com_final.x}"
    
        # Face count: two joined parallelogram prisms → expect 10 planar faces
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 8, \
            f"Face count should be >= 8 for two joined pages, got {face_count}"
    
        # No cylindrical faces (all planar)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"No cylindrical faces expected, got {cyl_faces}"
    
        print("[Final] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681053/gpt_generated.stl')
