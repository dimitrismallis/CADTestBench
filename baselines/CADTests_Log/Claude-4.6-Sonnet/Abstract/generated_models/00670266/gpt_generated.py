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
        tag_w = 40.0      # width
        tag_h = 60.0      # height
        tag_t = 5.0       # thickness (extrusion depth)
        r = 8.0           # top corner radius
        hole_d = 4.0      # hole diameter
        hole_r = hole_d / 2.0
        # Hole: centered horizontally, slightly below top edge
        hole_offset_from_top = hole_r + 4.0  # 6mm from top edge
    
        # Half-dimensions
        hw = tag_w / 2.0  # 20
        hh = tag_h / 2.0  # 30
    
        # Arc midpoint for 90° quarter-circle corners
        cos45 = math.cos(math.pi / 4)
        sin45 = math.sin(math.pi / 4)
        tr_mid = (hw - r + r * cos45, hh - r + r * sin45)   # top-right arc midpoint
        tl_mid = (-hw + r - r * cos45, hh - r + r * sin45)  # top-left arc midpoint
    
        # Hole world Y coordinate (tag centered at origin, top edge at y=+hh)
        hole_y_world = hh - hole_offset_from_top  # = 30 - 6 = 24
    
        # --- Step 1: Draw the tag profile (rectangle with rounded top corners only) ---
        profile = (
            cq.Workplane("XY")
            .moveTo(-hw, -hh)
            .lineTo(hw, -hh)
            .lineTo(hw, hh - r)
            .threePointArc(tr_mid, (hw - r, hh))
            .lineTo(-hw + r, hh)
            .threePointArc(tl_mid, (-hw, hh - r))
            .lineTo(-hw, -hh)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wires = profile.wires().size()
        print(f"[Step 1 - Profile] Wire count: {wires} (expected: 1)")
        print(f"[Step 1 - Profile] {'PASS' if wires >= 1 else 'MISMATCH: no wires found'}")
    
        # --- Step 2: Extrude the profile ---
        tag = profile.extrude(tag_t)
    
        # --- Debug: Step 2 ---
        bb = tag.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={tag_w:.2f}, y={tag_h:.2f}, z={tag_t:.2f}")
        vol = tag.val().Volume()
        rect_vol = tag_w * tag_h * tag_t
        corner_removed = 2 * (r * r - math.pi * r * r / 4) * tag_t
        approx_vol = rect_vol - corner_removed
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, approx expected: {approx_vol:.2f}")
        face_count = tag.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        bb_ok = abs(bb.xlen - tag_w) < 0.1 and abs(bb.ylen - tag_h) < 0.1 and abs(bb.zlen - tag_t) < 0.1
        print(f"[Step 2 - Extrude] {'PASS' if bb_ok else 'MISMATCH: bounding box wrong'}")
    
        # Report actual Z extents so we know where top/bottom faces are
        print(f"[Step 2 - Extrude] Z range: {bb.zmin:.2f} to {bb.zmax:.2f}")
    
        # --- Step 3: Add circular cutout (hole) near top center ---
        # Use an explicit workplane at the exact world position of the hole
        # The tag extrudes from Z=0 to Z=tag_t (workplane was XY at Z=0)
        # We create a cutter cylinder at the exact world position
        hole_cutter = (
            cq.Workplane(cq.Plane(origin=(0, hole_y_world, 0), normal=(0, 0, 1)))
            .circle(hole_r)
            .extrude(tag_t * 2)  # tall enough to cut through
        )
    
        tag = tag.cut(hole_cutter)
    
        # --- Debug: Step 3 ---
        bb = tag.val().BoundingBox()
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        vol_with_hole = tag.val().Volume()
        hole_vol = math.pi * hole_r**2 * tag_t
        expected_vol = approx_vol - hole_vol
        print(f"[Step 3 - Hole] Volume: {vol_with_hole:.2f}, expected approx: {expected_vol:.2f}")
        cyl_faces = tag.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (2 arc sides + 1 hole = 3 expected)")
        print(f"[Step 3 - Hole] Total faces: {tag.faces().size()}")
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces >= 1 else 'MISMATCH: no cylindrical face found'}")
    
        # Verify hole using isInside: hole center should be void
        shape = tag.val()
        hole_center_mid = cq.Vector(0, hole_y_world, tag_t / 2)
        is_void = not shape.isInside(hole_center_mid)
        print(f"[Step 3 - Hole] Hole center is void: {is_void} (expected: True)")
        print(f"[Step 3 - Hole] Hole void check: {'PASS' if is_void else 'MISMATCH: hole center is inside solid'}")
    
        # Verify using facesIntersectedByLine from well outside the solid
        # Start from below Z=0, shoot upward through hole center
        intersected = shape.facesIntersectedByLine(
            (0, hole_y_world, -1.0), (0, 0, 1)
        )
        print(f"[Step 3 - Hole] Faces intersected by vertical line through hole: {len(intersected)}")
    
        # Also verify body center is solid
        body_center = cq.Vector(0, 0, tag_t / 2)
        body_inside = shape.isInside(body_center)
        print(f"[Step 3 - Hole] Body center is inside solid: {body_inside} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = tag.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - tag_w) < TOL, \
            f"X extent: expected {tag_w}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - tag_h) < TOL, \
            f"Y extent: expected {tag_h}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - tag_t) < TOL, \
            f"Z extent: expected {tag_t}, got {bb.zlen:.4f}"
    
        # Volume checks
        vol_final = tag.val().Volume()
        full_rect_vol = tag_w * tag_h * tag_t
        assert vol_final < full_rect_vol, \
            f"Volume should be less than full rectangle ({full_rect_vol:.2f}), got {vol_final:.2f}"
        assert vol_final > 0, \
            f"Volume must be positive, got {vol_final:.2f}"
        assert abs(vol_final - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol_final:.2f}"
    
        # Cylindrical faces: 2 arc sides + 1 hole = 3
        cyl_count = tag.faces("%Cylinder").size()
        assert cyl_count >= 1, \
            f"Expected at least 1 cylindrical face (hole), got {cyl_count}"
    
        # Hole center must be void (not inside solid)
        shape = tag.val()
        hole_center_3d = cq.Vector(0, hole_y_world, tag_t / 2)
        assert not shape.isInside(hole_center_3d), \
            f"Hole center at (0, {hole_y_world}, {tag_t/2}) should be void, but is inside solid"
    
        # A point just beside the hole (within tag body) should be inside solid
        beside_hole = cq.Vector(hole_r + 1.0, hole_y_world, tag_t / 2)
        assert shape.isInside(beside_hole), \
            f"Point beside hole should be inside solid"
    
        # Center of tag body should be inside solid
        body_point = cq.Vector(0, 0, tag_t / 2)
        assert shape.isInside(body_point), \
            "Center of tag body should be inside the solid"
    
        # Top corners should be rounded (outside solid)
        top_right_corner = cq.Vector(hw, hh, tag_t / 2)
        assert not shape.isInside(top_right_corner), \
            "Top-right corner should be outside solid (rounded)"
        top_left_corner = cq.Vector(-hw, hh, tag_t / 2)
        assert not shape.isInside(top_left_corner), \
            "Top-left corner should be outside solid (rounded)"
    
        # Bottom corners should be sharp (points just inside should be inside solid)
        bottom_right_inner = cq.Vector(hw - 0.5, -hh + 0.5, tag_t / 2)
        assert shape.isInside(bottom_right_inner), \
            "Bottom-right inner point should be inside solid (sharp corner)"
        bottom_left_inner = cq.Vector(-hw + 0.5, -hh + 0.5, tag_t / 2)
        assert shape.isInside(bottom_left_inner), \
            "Bottom-left inner point should be inside solid (sharp corner)"
    
        print("\n[Final Verification] All assertions PASSED.")
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670266/gpt_generated.stl')
