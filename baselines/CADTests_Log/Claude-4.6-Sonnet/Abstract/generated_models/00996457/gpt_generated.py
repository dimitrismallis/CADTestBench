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
        R_large = 15.0       # radius of the two large overlapping circles
        R_small = 8.0        # radius of the two smaller cutout circles
        offset  = 6.0        # center offset from origin along X
        height  = 5.0        # extrusion height
    
        # Center positions
        c1 = (-offset, 0)   # left circle center
        c2 = ( offset, 0)   # right circle center
    
        # Verify overlap conditions (strict inequality required)
        d = 2 * offset
        print(f"[Params] d={d}, 2*R_large={2*R_large}, 2*R_small={2*R_small}")
        print(f"[Params] Large circles overlap: {d < 2*R_large} (need d={d} < {2*R_large})")
        print(f"[Params] Small circles overlap: {d < 2*R_small} (need d={d} < {2*R_small})")
        print(f"[Params] Small circles inside large: {R_small < R_large} (cutout fits inside base)")
    
        # Intersection area formula for two circles of radius R, center distance d:
        def circle_intersection_area(R, dist):
            if dist >= 2 * R:
                return 0.0
            return 2 * R**2 * math.acos(dist / (2 * R)) - (dist / 2) * math.sqrt(4 * R**2 - dist**2)
    
        def two_circle_union_area(R, dist):
            return 2 * math.pi * R**2 - circle_intersection_area(R, dist)
    
        # --- Step 1: Build the base solid (union of two large overlapping circles extruded) ---
        cyl1 = cq.Workplane("XY").center(c1[0], c1[1]).circle(R_large).extrude(height)
        cyl2 = cq.Workplane("XY").center(c2[0], c2[1]).circle(R_large).extrude(height)
        base = cyl1.union(cyl2)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        A_union_large = two_circle_union_area(R_large, d)
        expected_vol = A_union_large * height
        print(f"[Step 1 - Base extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base extrude] Expected bbox: x~{2*offset + 2*R_large:.2f}, y~{2*R_large:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base extrude] Volume: {vol:.2f}, Expected ~{expected_vol:.2f}")
        print(f"[Step 1 - Base extrude] Faces: {base.faces().size()}")
        print(f"[Step 1 - Base extrude] Z height {'PASS' if abs(bb.zlen - height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Base extrude] Y extent {'PASS' if abs(bb.ylen - 2*R_large) < 0.5 else 'MISMATCH'}")
        vol_err1 = abs(vol - expected_vol) / expected_vol
        print(f"[Step 1 - Base extrude] Volume {'PASS' if vol_err1 < 0.02 else f'MISMATCH err={vol_err1:.4f}'}")
    
        # --- Step 2: Build the cut solid (union of two small overlapping circles extruded) ---
        cut1 = cq.Workplane("XY").center(c1[0], c1[1]).circle(R_small).extrude(height)
        cut2 = cq.Workplane("XY").center(c2[0], c2[1]).circle(R_small).extrude(height)
        cut_solid = cut1.union(cut2)
    
        # --- Debug: Step 2 ---
        bb2 = cut_solid.val().BoundingBox()
        vol2 = cut_solid.val().Volume()
        A_union_small = two_circle_union_area(R_small, d)
        expected_vol2 = A_union_small * height
        print(f"[Step 2 - Cut solid] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cut solid] Expected bbox: x~{2*offset + 2*R_small:.2f}, y~{2*R_small:.2f}, z={height:.2f}")
        print(f"[Step 2 - Cut solid] Volume: {vol2:.2f}, Expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Cut solid] Faces: {cut_solid.faces().size()}")
        print(f"[Step 2 - Cut solid] Z height {'PASS' if abs(bb2.zlen - height) < 0.1 else 'MISMATCH'}")
        vol_err2 = abs(vol2 - expected_vol2) / expected_vol2
        print(f"[Step 2 - Cut solid] Volume {'PASS' if vol_err2 < 0.02 else f'MISMATCH err={vol_err2:.4f}'}")
        print(f"[Step 2 - Cut solid] Cut smaller than base {'PASS' if vol2 < vol else 'MISMATCH'}")
        print(f"[Step 2 - Cut solid] Small circles overlap {'PASS' if d < 2*R_small else 'MISMATCH - circles do not overlap!'}")
    
        # --- Step 3: Subtract the cut solid from the base ---
        result = base.cut(cut_solid)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol - expected_vol2
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"[Step 3 - After cut] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - After cut] Volume: {vol3:.2f}, Expected ~{expected_vol3:.2f}")
        print(f"[Step 3 - After cut] Total faces: {total_faces}")
        print(f"[Step 3 - After cut] Cylindrical faces: {cyl_faces} (expect >=2 for inner hole walls)")
        print(f"[Step 3 - After cut] Volume reduced {'PASS' if vol3 < vol else 'MISMATCH'}")
        print(f"[Step 3 - After cut] Volume positive {'PASS' if vol3 > 0 else 'MISMATCH'}")
        print(f"[Step 3 - After cut] Z height {'PASS' if abs(bb3.zlen - height) < 0.1 else 'MISMATCH'}")
        vol_ratio = abs(vol3 - expected_vol3) / expected_vol3
        print(f"[Step 3 - After cut] Volume accuracy {'PASS' if vol_ratio < 0.02 else f'MISMATCH ratio={vol_ratio:.4f}'}")
    
        # Containment checks
        # Centers of small circles should be holes (not inside solid)
        center_c1_inside = result.val().isInside((-offset, 0, height / 2))
        center_c2_inside = result.val().isInside(( offset, 0, height / 2))
        # Point in the ring material: outside small circle, inside large circle (far left)
        ring_pt_x = -(offset + (R_small + R_large) / 2)
        ring_point_inside = result.val().isInside((ring_pt_x, 0, height / 2))
        # Point in the overlap region of the two large circles but outside small circles
        # At x=0, y=0 — inside both large circles; check if it's inside small circles too
        origin_in_large = (d/2 < R_large)   # True: origin is inside both large circles
        origin_in_small = (d/2 < R_small)   # check if origin is also inside small circles
        origin_inside_result = result.val().isInside((0, 0, height / 2))
        print(f"[Step 3 - After cut] Center c1 inside solid: {center_c1_inside} (expect False - it's a hole)")
        print(f"[Step 3 - After cut] Center c2 inside solid: {center_c2_inside} (expect False - it's a hole)")
        print(f"[Step 3 - After cut] Ring point ({ring_pt_x:.1f},0,{height/2}) inside solid: {ring_point_inside} (expect True)")
        print(f"[Step 3 - After cut] Origin in large circles: {origin_in_large}, in small circles: {origin_in_small}")
        print(f"[Step 3 - After cut] Origin inside result: {origin_inside_result} (expect False since origin is in small circle overlap)")
        print(f"[Step 3 - After cut] Hole check c1 {'PASS' if not center_c1_inside else 'MISMATCH'}")
        print(f"[Step 3 - After cut] Hole check c2 {'PASS' if not center_c2_inside else 'MISMATCH'}")
        print(f"[Step 3 - After cut] Ring material {'PASS' if ring_point_inside else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Overlap conditions must be strictly satisfied
        assert d < 2 * R_large, f"Large circles must overlap: d={d} must be < {2*R_large}"
        assert d < 2 * R_small, f"Small circles must overlap: d={d} must be < {2*R_small}"
    
        # Bounding box
        assert abs(bb3.zlen - height) < 0.1, \
            f"Z height: expected {height}, got {bb3.zlen}"
        assert abs(bb3.ylen - 2 * R_large) < TOL, \
            f"Y extent: expected ~{2*R_large}, got {bb3.ylen}"
        expected_xlen = 2 * offset + 2 * R_large
        assert abs(bb3.xlen - expected_xlen) < TOL, \
            f"X extent: expected ~{expected_xlen}, got {bb3.xlen}"
    
        # Volume checks
        assert vol3 > 0, f"Volume must be positive, got {vol3}"
        assert vol3 < vol, f"Result volume {vol3:.2f} should be less than base volume {vol:.2f}"
        assert vol_ratio < 0.02, \
            f"Volume error too large: ratio={vol_ratio:.4f} (got {vol3:.2f}, expected ~{expected_vol3:.2f})"
    
        # Cylindrical faces (inner hole walls from the cutout)
        assert cyl_faces >= 2, \
            f"Expected at least 2 cylindrical faces (hole walls), got {cyl_faces}"
    
        # Hole containment: centers of small circles must be holes (not inside solid)
        assert not center_c1_inside, \
            f"Center of left small circle (-{offset},0) should be a hole, not inside solid"
        assert not center_c2_inside, \
            f"Center of right small circle ({offset},0) should be a hole, not inside solid"
    
        # Ring material must exist
        assert ring_point_inside, \
            f"Ring material at ({ring_pt_x:.1f}, 0, {height/2}) should be inside solid"
    
        # Origin should be inside the hole (overlap of small circles)
        assert not origin_inside_result, \
            f"Origin (0,0,{height/2}) should be inside the hole region, not in solid"
    
        # Single connected solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00996457/gpt_generated.stl')
