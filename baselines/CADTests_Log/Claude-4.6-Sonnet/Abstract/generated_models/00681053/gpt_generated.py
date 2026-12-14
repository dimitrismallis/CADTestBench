import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        page_width = 80.0      # width of each page (from spine outward)
        page_depth = 120.0     # depth of book (extrusion along Y)
        page_thick = 3.0       # thickness of each page
        # Opening angle between the two pages = 150 degrees (obtuse)
        # Each page makes 75 degrees with the spine (vertical/Z axis)
        half_angle_deg = 75.0  # angle each page makes with vertical (Z axis)
        half_angle_rad = math.radians(half_angle_deg)
    
        # --- Step 1: Build the cross-section profile in XZ plane ---
        # The spine is at origin. Each page extends outward at half_angle from vertical.
        # Page surface direction (from spine outward along page surface):
        alpha = half_angle_rad
        sx = math.sin(alpha)   # x component of page direction
        sz = math.cos(alpha)   # z component of page direction
    
        # Perpendicular to page surface (thickness direction, pointing away from book interior)
        # Rotate page direction 90° clockwise in XZ: (sz, -sx)
        tx = sz    # thickness direction x component
        tz = -sx   # thickness direction z component
    
        # Four corners of right page cross-section (in XZ plane):
        # Inner surface (book interior side): from spine (0,0) to tip
        # Outer surface: offset by page_thick in thickness direction
        r_p1 = (0.0, 0.0)                                          # spine inner
        r_p2 = (page_width * sx, page_width * sz)                  # tip inner
        r_p3 = (page_width * sx + page_thick * tx,
                 page_width * sz + page_thick * tz)                # tip outer
        r_p4 = (page_thick * tx, page_thick * tz)                  # spine outer
    
        print(f"[Step 1 - Profile] Right page corners (XZ):")
        print(f"  p1 (spine inner): ({r_p1[0]:.4f}, {r_p1[1]:.4f})")
        print(f"  p2 (tip inner):   ({r_p2[0]:.4f}, {r_p2[1]:.4f})")
        print(f"  p3 (tip outer):   ({r_p3[0]:.4f}, {r_p3[1]:.4f})")
        print(f"  p4 (spine outer): ({r_p4[0]:.4f}, {r_p4[1]:.4f})")
    
        # Verify thickness: distance from p1 to p4 should equal page_thick
        dist_p1_p4 = math.sqrt((r_p4[0]-r_p1[0])**2 + (r_p4[1]-r_p1[1])**2)
        print(f"  Thickness (p1->p4): {dist_p1_p4:.4f} (expected {page_thick})")
        print(f"  {'PASS' if abs(dist_p1_p4 - page_thick) < 0.01 else 'MISMATCH: thickness wrong'}")
    
        # Left page: mirror of right page about Z axis (negate X)
        l_p1 = (0.0, 0.0)
        l_p2 = (-page_width * sx, page_width * sz)
        l_p3 = (-page_width * sx - page_thick * tx,
                  page_width * sz + page_thick * tz)
        l_p4 = (-page_thick * tx, page_thick * tz)
    
        print(f"[Step 1 - Profile] Left page corners (XZ):")
        print(f"  p1 (spine inner): ({l_p1[0]:.4f}, {l_p1[1]:.4f})")
        print(f"  p2 (tip inner):   ({l_p2[0]:.4f}, {l_p2[1]:.4f})")
        print(f"  p3 (tip outer):   ({l_p3[0]:.4f}, {l_p3[1]:.4f})")
        print(f"  p4 (spine outer): ({l_p4[0]:.4f}, {l_p4[1]:.4f})")
    
        # --- Step 2: Create right page by extruding its cross-section profile ---
        # Profile is in XZ plane, extrude along Y (both directions for centering)
        # Use page_depth/2 with both=True so total Y extent = page_depth
        right_page = (
            cq.Workplane("XZ")
            .moveTo(r_p1[0], r_p1[1])
            .lineTo(r_p2[0], r_p2[1])
            .lineTo(r_p3[0], r_p3[1])
            .lineTo(r_p4[0], r_p4[1])
            .close()
            .extrude(page_depth / 2, both=True)
        )
    
        # --- Debug: Step 2 ---
        bb = right_page.val().BoundingBox()
        vol = right_page.val().Volume()
        expected_vol = page_width * page_depth * page_thick
        print(f"\n[Step 2 - Right page] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Right page] Expected Y (depth): {page_depth:.2f}, got {bb.ylen:.2f}")
        print(f"[Step 2 - Right page] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Right page] Faces: {right_page.faces().size()}")
        print(f"[Step 2 - Right page] Y depth: {'PASS' if abs(bb.ylen - page_depth) < 0.1 else 'MISMATCH: Y depth wrong'}")
        print(f"[Step 2 - Right page] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Create left page ---
        left_page = (
            cq.Workplane("XZ")
            .moveTo(l_p1[0], l_p1[1])
            .lineTo(l_p2[0], l_p2[1])
            .lineTo(l_p3[0], l_p3[1])
            .lineTo(l_p4[0], l_p4[1])
            .close()
            .extrude(page_depth / 2, both=True)
        )
    
        # --- Debug: Step 3 ---
        bb = left_page.val().BoundingBox()
        vol = left_page.val().Volume()
        print(f"\n[Step 3 - Left page] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Left page] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 3 - Left page] Faces: {left_page.faces().size()}")
        print(f"[Step 3 - Left page] Y depth: {'PASS' if abs(bb.ylen - page_depth) < 0.1 else 'MISMATCH: Y depth wrong'}")
        print(f"[Step 3 - Left page] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Union the two pages ---
        result = right_page.union(left_page)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_union_vol = 2 * page_width * page_depth * page_thick
        face_count = result.faces().size()
        edge_count = result.edges().size()
        center = result.val().CenterOfBoundBox()
        print(f"\n[Step 4 - Union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 4 - Union] Volume: {vol:.2f} (expected ~{expected_union_vol:.2f})")
        print(f"[Step 4 - Union] Faces: {face_count}, Edges: {edge_count}")
        print(f"[Step 4 - Union] BBox center: ({center.x:.3f}, {center.y:.3f}, {center.z:.3f})")
        print(f"[Step 4 - Union] X-symmetry: {'PASS' if abs(center.x) < 0.1 else 'MISMATCH: not symmetric'}")
        print(f"[Step 4 - Union] Y-symmetry: {'PASS' if abs(center.y) < 0.1 else 'MISMATCH: not Y-centered'}")
        print(f"[Step 4 - Union] Y depth: {'PASS' if abs(bb.ylen - page_depth) < 0.1 else 'MISMATCH: Y depth wrong'}")
        print(f"[Step 4 - Union] Volume: {'PASS' if abs(vol - expected_union_vol) / expected_union_vol < 0.05 else 'MISMATCH: volume wrong'}")
        print(f"[Step 4 - Union] Z range: [{bb.zmin:.2f}, {bb.zmax:.2f}]")
        print(f"[Step 4 - Union] X range: [{bb.xmin:.2f}, {bb.xmax:.2f}]")
    
        # Expected Z max: page_width * cos(alpha) (inner tip height)
        expected_zmax = page_width * sz
        print(f"[Step 4 - Union] Expected Z max ~{expected_zmax:.2f}, got {bb.zmax:.2f}")
    
        # --- Final object verification ---
        TOL = 1.0
    
        # Volume: two pages, negligible overlap at spine edge
        actual_vol = result.val().Volume()
        expected_vol_final = 2 * page_width * page_depth * page_thick
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.05, \
            f"Volume: expected ~{expected_vol_final:.1f}, got {actual_vol:.1f}"
    
        # Y dimension should equal page_depth
        bb = result.val().BoundingBox()
        assert abs(bb.ylen - page_depth) < TOL, \
            f"Y (depth): expected {page_depth}, got {bb.ylen:.2f}"
    
        # X symmetry: bounding box center X should be ~0
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, \
            f"X symmetry: expected center.x ~0, got {center.x:.3f}"
    
        # Y symmetry: bounding box center Y should be ~0 (extruded both=True)
        assert abs(center.y) < TOL, \
            f"Y symmetry: expected center.y ~0, got {center.y:.3f}"
    
        # No cylindrical faces (all planar)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Face count: two parallelogram pages joined at spine = at least 8 faces
        face_count = result.faces().size()
        assert face_count >= 8, \
            f"Face count: expected >= 8, got {face_count}"
    
        # Z max should be positive (pages open upward)
        assert bb.zmax > 0, \
            f"Z max should be positive, got {bb.zmax:.2f}"
    
        # X extent should be symmetric (xmin ≈ -xmax)
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"X not symmetric: xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}"
    
        # The spine runs along Y at x≈0, z≈0 — check a point near spine is on/in solid
        # Point slightly inside right page near spine
        pt_right_near_spine = (page_thick * tx / 2, 0, page_thick * tz / 2 + 0.1)
        inside_right = result.val().isInside(pt_right_near_spine)
        print(f"[Final] Point near right spine {pt_right_near_spine} inside: {inside_right}")
    
        # Point at the outer tip of right page should be inside
        pt_right_tip = (page_width * sx * 0.9, 0, page_width * sz * 0.9)
        inside_tip = result.val().isInside(pt_right_tip)
        print(f"[Final] Point near right tip {tuple(f'{v:.2f}' for v in pt_right_tip)} inside: {inside_tip}")
    
        print("\n[Final verification] All assertions PASSED")
        print(f"[Final] Open book: {face_count} faces, volume={actual_vol:.1f} mm³")
        print(f"[Final] BBox: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
        print(f"[Final] Opening angle: {2 * half_angle_deg}° (obtuse)")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681053/gpt_generated.stl')
