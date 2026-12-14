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
        rect_width = 40.0       # rectangle width
        rect_height = 60.0      # rectangle height (straight part)
        semi_radius = rect_width / 2  # = 20.0, semicircle radius matches half-width
        extrude_depth = 5.0     # thickness of the tag
    
        # Hole parameters: diameter = semicircle_diameter / 4
        semi_diameter = 2 * semi_radius  # = 40.0
        hole_diameter = semi_diameter / 4  # = 10.0
        hole_radius = hole_diameter / 2    # = 5.0
    
        # Key coordinates (profile in XY plane):
        top_y = rect_height / 2       # 30
        bottom_y = -rect_height / 2   # -30 (semicircle center y)
        half_w = rect_width / 2       # 20
    
        print(f"[Params] rect_width={rect_width}, rect_height={rect_height}, semi_radius={semi_radius}")
        print(f"[Params] extrude_depth={extrude_depth}, hole_diameter={hole_diameter}")
        print(f"[Params] top_y={top_y}, bottom_y={bottom_y}, half_w={half_w}")
        print(f"[Params] Total height of profile = {rect_height + semi_radius} (rect + semicircle)")
    
        # --- Step 1: Create the 2D tag profile ---
        # Profile: start at top-left corner, go clockwise:
        # Top-left (-20, 30) -> Top-right (20, 30) -> Bottom-right (20, -30)
        # -> Semicircle arc from (20, -30) through (0, -50) to (-20, -30)
        # -> Back to Top-left (-20, 30)
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_w, top_y)          # top-left
            .lineTo(half_w, top_y)           # top edge
            .lineTo(half_w, bottom_y)        # right edge down
            .threePointArc((0, bottom_y - semi_radius), (-half_w, bottom_y))  # semicircle at bottom
            .lineTo(-half_w, top_y)          # left edge up
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        print(f"[Step 1 - Profile] Number of wires on stack: {profile.size()}")
    
        # --- Step 2: Extrude the profile ---
        tag_solid = profile.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = tag_solid.val().BoundingBox()
        vol = tag_solid.val().Volume()
        expected_rect_area = rect_width * rect_height
        expected_semi_area = math.pi * semi_radius**2 / 2
        expected_profile_area = expected_rect_area + expected_semi_area
        expected_vol = expected_profile_area * extrude_depth
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected bbox: x={rect_width:.1f}, y={rect_height + semi_radius:.1f}, z={extrude_depth:.1f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.3f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] Face count: {tag_solid.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - rect_width) < 0.1 and abs(bb.zlen - extrude_depth) < 0.1 else 'MISMATCH: bbox wrong'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Create circular cutout at center of semicircle ---
        # Semicircle center is at (0, bottom_y) = (0, -30) in XY
        # The hole goes through the full extrude depth (z direction)
        # We work from the top face (>Z) and position the hole at (0, bottom_y)
    
        tag_with_hole = (
            tag_solid
            .faces(">Z")
            .workplane()
            .center(0, bottom_y)   # move to semicircle center in workplane coords
            .hole(hole_diameter)   # through hole with diameter = 10
        )
    
        # --- Debug: Step 3 ---
        bb2 = tag_with_hole.val().BoundingBox()
        vol2 = tag_with_hole.val().Volume()
        hole_vol = math.pi * hole_radius**2 * extrude_depth
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = tag_with_hole.faces("%Cylinder").size()
        circ_edges = tag_with_hole.edges("%Circle").size()
        print(f"[Step 3 - Hole] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 3 - Hole] Volume: {vol2:.3f}")
        print(f"[Step 3 - Hole] Expected volume: {expected_vol2:.3f}")
        # OCCT splits a full 360-degree cylinder into 2 half-cylinder faces
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 2, OCCT splits full cylinder into 2 half-faces)")
        print(f"[Step 3 - Hole] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Hole] Cylinder faces {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
        # Each half-cylinder face has 2 semicircular edges (top + bottom) => 2 * 2 = 4 total
        print(f"[Step 3 - Hole] Circular edges: {circ_edges} (expected: 4 — 2 per half-cylinder face, top and bottom)")
        print(f"[Step 3 - Hole] Circular edges {'PASS' if circ_edges == 4 else 'MISMATCH'}")
    
        # Verify hole is inside the semicircle region
        solid_shape = tag_with_hole.val()
        # Point at semicircle center should NOT be inside (it's the hole)
        hole_center_point = (0, bottom_y, extrude_depth / 2)
        is_inside_hole = solid_shape.isInside(hole_center_point)
        print(f"[Step 3 - Hole] Point at hole center is inside solid: {is_inside_hole} (expected: False)")
    
        # Point just outside hole radius but inside semicircle should be inside
        test_point = (hole_radius + 1, bottom_y, extrude_depth / 2)
        is_inside_semi = solid_shape.isInside(test_point)
        print(f"[Step 3 - Hole] Point near hole edge inside solid: {is_inside_semi} (expected: True)")
    
        result = tag_with_hole
    
        # --- Final object verification ---
        TOL = 0.1
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - rect_width) < TOL, \
            f"X extent: expected {rect_width}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - (rect_height + semi_radius)) < TOL, \
            f"Y extent: expected {rect_height + semi_radius}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth}, got {bb_final.zlen}"
    
        # Volume check
        vol_final = result.val().Volume()
        expected_rect_area = rect_width * rect_height
        expected_semi_area = math.pi * semi_radius**2 / 2
        expected_profile_area = expected_rect_area + expected_semi_area
        hole_vol = math.pi * hole_radius**2 * extrude_depth
        expected_vol_final = expected_profile_area * extrude_depth - hole_vol
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # OCCT splits a full 360-degree cylindrical hole into 2 half-cylinder faces
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2 (OCCT splits full cylinder into 2 half-faces), got {result.faces('%Cylinder').size()}"
    
        # Each half-cylinder has 2 semicircular edges (top + bottom) => 4 total circular edges
        assert result.edges("%Circle").size() == 4, \
            f"Circular edges: expected 4 (2 per half-cylinder face), got {result.edges('%Circle').size()}"
    
        # Hole center should NOT be inside solid
        solid_shape = result.val()
        assert not solid_shape.isInside((0, bottom_y, extrude_depth / 2)), \
            "Hole center should be outside the solid (hole not created properly)"
    
        # A point well inside the rectangle body should be inside
        assert solid_shape.isInside((0, 0, extrude_depth / 2)), \
            "Center of rectangle body should be inside the solid"
    
        # A point at the bottom of the semicircle (away from hole) should be inside
        assert solid_shape.isInside((0, bottom_y - semi_radius + 2, extrude_depth / 2)), \
            "Bottom of semicircle should be inside the solid"
    
        # A point outside the tag entirely should NOT be inside
        assert not solid_shape.isInside((0, bottom_y - semi_radius - 5, extrude_depth / 2)), \
            "Point outside tag boundary should not be inside the solid"
    
        # A point above the tag (z > extrude_depth) should NOT be inside
        assert not solid_shape.isInside((0, 0, extrude_depth + 5)), \
            "Point above tag should not be inside the solid"
    
        # Hole radius check: point just inside hole radius should be outside solid
        assert not solid_shape.isInside((0, bottom_y, extrude_depth / 2)), \
            "Point at hole axis should be outside solid"
    
        # Point at hole_radius - small epsilon should be outside solid (inside hole)
        assert not solid_shape.isInside((hole_radius * 0.5, bottom_y, extrude_depth / 2)), \
            "Point inside hole radius should be outside solid"
    
        print(f"\n[Final] All assertions PASSED")
        print(f"[Final] Tag dimensions: {bb_final.xlen:.2f} x {bb_final.ylen:.2f} x {bb_final.zlen:.2f}")
        print(f"[Final] Volume: {vol_final:.2f} (expected: {expected_vol_final:.2f})")
        print(f"[Final] Hole diameter: {hole_diameter:.2f} (= semicircle_diameter/4 = {semi_diameter:.2f}/4)")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00031303/gpt_generated.stl')
