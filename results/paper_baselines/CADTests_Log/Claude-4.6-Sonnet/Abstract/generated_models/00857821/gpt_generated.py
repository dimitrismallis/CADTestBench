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
        r = 10.0        # radius of each lobe circle
        extrude_h = 10.0  # extrusion height
    
        # Heart shape description:
        # Two circles of radius r centered at (-r, 0) and (r, 0) form the top lobes.
        # The bottom point is at (0, -2*r).
        # Profile outline:
        #   - Left arc:  from (0,0) through (-r, r) to (-2r, 0)   [left semicircle]
        #   - Left line: from (-2r, 0) to (0, -2r)                [left bottom edge]
        #   - Right line: from (0, -2r) to (2r, 0)                [right bottom edge]
        #   - Right arc: from (2r, 0) through (r, r) to (0, 0)    [right semicircle]
        #
        # Exact area = 2*(pi*r^2/2) + 2*(1/2 * 2r * 2r)
        #            = pi*r^2 + 4*r^2
        #            = (pi + 4)*r^2
        # Exact volume = (pi + 4)*r^2 * h
    
        # Key points on the heart outline:
        p_center_top = (0, 0)       # where lobes meet at top center
        p_left_top   = (-r, r)      # top of left lobe (arc midpoint)
        p_left_end   = (-2*r, 0)    # leftmost point
        p_bottom     = (0, -2*r)    # bottom tip
        p_right_end  = (2*r, 0)     # rightmost point
        p_right_top  = (r, r)       # top of right lobe (arc midpoint)
    
        # --- Step 1: Build the heart 2D profile using Sketch API ---
        heart_sketch = (
            cq.Sketch()
            # Left lobe arc: from (0,0) through (-r, r) to (-2r, 0)
            .arc(p_center_top, p_left_top, p_left_end)
            # Left side line: from (-2r, 0) to bottom tip (0, -2r)
            .segment(p_left_end, p_bottom)
            # Right side line: from bottom tip (0, -2r) to (2r, 0)
            .segment(p_bottom, p_right_end)
            # Right lobe arc: from (2r, 0) through (r, r) to (0, 0)
            .arc(p_right_end, p_right_top, p_center_top)
            # Assemble edges into a face
            .assemble(tag="heart_face")
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Heart Sketch] Sketch created successfully")
        print(f"[Step 1 - Heart Sketch] Expected heart profile with 4 edges (2 arcs + 2 lines)")
    
        # --- Step 2: Extrude the heart profile ---
        result = cq.Workplane("XY").placeSketch(heart_sketch).extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected approx: xlen~{4*r:.1f}, ylen~{3*r:.1f}, zlen~{extrude_h:.1f}")
        print(f"[Step 2 - Extrude] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
    
        vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
    
        face_count  = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Total faces: {face_count}")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 2, one per lobe arc)")
        print(f"[Step 2 - Extrude] Planar faces: {plane_faces} (expected: 4, top+bottom+2 side triangles)")
    
        # Correct exact area: two semicircles + two right triangles
        # Area = pi*r^2 + 4*r^2 = (pi+4)*r^2
        exact_area = (math.pi + 4) * r**2
        exact_vol  = exact_area * extrude_h
        print(f"[Step 2 - Extrude] Exact expected volume: {exact_vol:.2f}  [(pi+4)*r^2*h]")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - exact_vol) < 1.0 else 'MISMATCH'} (got {vol:.2f})")
    
        # Bounding box checks
        x_ok = abs(bb.xlen - 4*r) < 0.5
        y_ok = abs(bb.ylen - 3*r) < 0.5
        z_ok = abs(bb.zlen - extrude_h) < 0.1
        print(f"[Step 2 - Extrude] X span check: {'PASS' if x_ok else 'MISMATCH'} (got {bb.xlen:.2f}, expected ~{4*r:.1f})")
        print(f"[Step 2 - Extrude] Y span check: {'PASS' if y_ok else 'MISMATCH'} (got {bb.ylen:.2f}, expected ~{3*r:.1f})")
        print(f"[Step 2 - Extrude] Z span check: {'PASS' if z_ok else 'MISMATCH'} (got {bb.zlen:.2f}, expected {extrude_h:.1f})")
    
        # --- Step 3: Check the heart has a bottom tip ---
        bottom_vertices = result.vertices("<Y").size()
        print(f"[Step 3 - Bottom tip] Vertices at min Y: {bottom_vertices} (expect 1 or 2 for the tip)")
    
        # --- Final object verification ---
        TOL = 0.5
        VOL_TOL = 1.0  # tight tolerance since we have exact formula
    
        # 1. Bounding box X: heart spans from -2r to +2r = 4r wide
        assert abs(bb.xlen - 4*r) < TOL, \
            f"X span: expected ~{4*r:.1f}, got {bb.xlen:.2f}"
    
        # 2. Bounding box Y: from -2r (bottom tip) to +r (top of lobes) = 3r tall
        assert abs(bb.ylen - 3*r) < TOL, \
            f"Y span: expected ~{3*r:.1f}, got {bb.ylen:.2f}"
    
        # 3. Bounding box Z: extrusion height
        assert abs(bb.zlen - extrude_h) < 0.1, \
            f"Z height: expected {extrude_h:.1f}, got {bb.zlen:.2f}"
    
        # 4. Volume matches exact formula: (pi + 4) * r^2 * h
        assert abs(vol - exact_vol) < VOL_TOL, \
            f"Volume: expected {exact_vol:.2f} [(pi+4)*r^2*h], got {vol:.2f}"
    
        # 5. Has exactly 2 cylindrical faces (from the two arc lobes)
        assert cyl_faces == 2, \
            f"Expected 2 cylindrical faces (arc lobes), got {cyl_faces}"
    
        # 6. Has exactly 4 planar faces (top, bottom, left triangle side, right triangle side)
        assert plane_faces == 4, \
            f"Expected 4 planar faces, got {plane_faces}"
    
        # 7. Total face count == 6
        assert face_count == 6, \
            f"Expected 6 faces total, got {face_count}"
    
        # 8. The solid is symmetric about X=0
        cx = (bb.xmin + bb.xmax) / 2
        assert abs(cx) < TOL, \
            f"Heart should be symmetric about X=0, center X = {cx:.2f}"
    
        # 9. Bottom tip: minimum Y should be at -2r
        assert abs(bb.ymin - (-2*r)) < TOL, \
            f"Bottom tip Y: expected {-2*r:.1f}, got {bb.ymin:.2f}"
    
        # 10. Top of lobes: maximum Y should be at +r
        assert abs(bb.ymax - r) < TOL, \
            f"Top of lobes Y: expected {r:.1f}, got {bb.ymax:.2f}"
    
        # 11. The solid contains a point near the center of the heart
        heart_center = cq.Vector(0, -r/2, extrude_h/2)
        assert result.val().isInside(heart_center), \
            f"Heart solid should contain point near center {heart_center}"
    
        # 12. The solid does NOT contain a point far outside
        outside_pt = cq.Vector(3*r, 3*r, extrude_h/2)
        assert not result.val().isInside(outside_pt), \
            f"Heart solid should NOT contain point far outside {outside_pt}"
    
        # 13. Z extents: bottom at z=0, top at z=extrude_h
        assert abs(bb.zmin - 0.0) < 0.1, \
            f"Z min: expected 0.0, got {bb.zmin:.2f}"
        assert abs(bb.zmax - extrude_h) < 0.1, \
            f"Z max: expected {extrude_h:.1f}, got {bb.zmax:.2f}"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00857821/gpt_generated.stl')
