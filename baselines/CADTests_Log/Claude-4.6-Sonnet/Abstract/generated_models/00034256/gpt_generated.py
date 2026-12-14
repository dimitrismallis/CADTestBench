import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_w = 40.0      # outer width of U
        outer_h = 30.0      # outer height of U arms
        wall_t  = 8.0       # wall thickness (arm width and bottom thickness)
        cap_w   = 54.0      # cap rectangle width (wider than U)
        cap_h   = 8.0       # cap rectangle height
        depth   = 15.0      # extrusion depth
    
        # Inner cavity dimensions
        inner_w = outer_w - 2 * wall_t   # 40 - 16 = 24
        inner_h = outer_h - wall_t       # 30 - 8  = 22  (open at top, filled by cap)
    
        # Total profile height = outer_h + cap_h = 30 + 8 = 38
        total_h = outer_h + cap_h
    
        # --- Step 1: Build outer profile (U body + cap as one solid polygon) ---
        # The outer profile is the bounding shape of the bracket.
        # We draw it as a closed polygon, then subtract the inner cavity.
        #
        # Outer profile vertices (counter-clockwise from bottom-left of U):
        #   (-outer_w/2, 0)           bottom-left of U
        #   ( outer_w/2, 0)           bottom-right of U
        #   ( outer_w/2, outer_h)     top-right of U right arm
        #   ( cap_w/2,   outer_h)     cap bottom-right
        #   ( cap_w/2,   outer_h+cap_h)  cap top-right
        #   (-cap_w/2,   outer_h+cap_h)  cap top-left
        #   (-cap_w/2,   outer_h)     cap bottom-left
        #   (-outer_w/2, outer_h)     top-left of U left arm
        #   close back to start
        #
        # Then subtract inner cavity rectangle:
        #   centered at (0, wall_t + inner_h/2)
        #   width = inner_w, height = inner_h
    
        hw = outer_w / 2
        cw = cap_w / 2
        iw = inner_w / 2
    
        # Use Sketch API: outer polygon + subtract inner rect
        s = (
            cq.Sketch()
            # Outer profile as a polygon (face)
            .polygon([
                (-hw,  0),
                ( hw,  0),
                ( hw,  outer_h),
                ( cw,  outer_h),
                ( cw,  outer_h + cap_h),
                (-cw,  outer_h + cap_h),
                (-cw,  outer_h),
                (-hw,  outer_h),
            ], mode="a")
            # Subtract inner cavity rectangle
            .push([(0, wall_t + inner_h / 2)])
            .rect(inner_w, inner_h, mode="s")
        )
    
        # --- Debug: Step 1 (sketch) ---
        print(f"[Step 1 - Sketch] Sketch created successfully")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={cap_w:.1f}, y={total_h:.1f}, z={depth:.1f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
    
        # Expected volume:
        # Outer U area = outer_w * outer_h
        # Cap area = cap_w * cap_h
        # Inner cavity area = inner_w * inner_h
        # Total area = outer_w*outer_h + cap_w*cap_h - inner_w*inner_h
        u_outer_area = outer_w * outer_h
        cap_area     = cap_w * cap_h
        inner_area   = inner_w * inner_h
        profile_area = u_outer_area + cap_area - inner_area
        expected_vol = profile_area * depth
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Profile area: {profile_area:.2f}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) < 1.0 else f'MISMATCH: got {vol:.2f} expected {expected_vol:.2f}'}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()}")
    
        # --- Debug: geometry checks ---
        solid = result.val()
    
        # Point inside bottom wall (should be inside)
        p_bottom = cq.Vector(0, wall_t / 2, depth / 2)
        print(f"[Step 2 - Check] Bottom wall point inside: {solid.isInside(p_bottom)} (expected True)")
    
        # Point inside inner cavity (should be outside = cavity)
        p_cavity = cq.Vector(0, wall_t + inner_h / 2, depth / 2)
        print(f"[Step 2 - Check] Cavity point inside: {solid.isInside(p_cavity)} (expected False)")
    
        # Point inside cap (should be inside)
        p_cap = cq.Vector(0, outer_h + cap_h / 2, depth / 2)
        print(f"[Step 2 - Check] Cap center point inside: {solid.isInside(p_cap)} (expected True)")
    
        # Point in cap overhang (beyond U width, should be inside)
        p_overhang = cq.Vector((hw + cw) / 2, outer_h + cap_h / 2, depth / 2)
        print(f"[Step 2 - Check] Cap overhang point inside: {solid.isInside(p_overhang)} (expected True)")
    
        # Point outside entirely
        p_outside = cq.Vector(cw + 5, outer_h + cap_h / 2, depth / 2)
        print(f"[Step 2 - Check] Outside point inside: {solid.isInside(p_outside)} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.5
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - cap_w) < TOL, \
            f"X width: expected {cap_w}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - total_h) < TOL, \
            f"Y height: expected {total_h}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z depth: expected {depth}, got {bb.zlen:.3f}"
    
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.1f}, got {vol:.1f}"
    
        # Inner cavity must be hollow (point inside cavity is outside solid)
        assert not solid.isInside(p_cavity), \
            f"Cavity point {p_cavity} should be outside solid (U cavity must be hollow)"
    
        # Bottom wall must be solid
        assert solid.isInside(p_bottom), \
            f"Bottom wall point {p_bottom} should be inside solid"
    
        # Cap must be solid
        assert solid.isInside(p_cap), \
            f"Cap point {p_cap} should be inside solid"
    
        # Cap overhang (beyond U width) must be solid
        assert solid.isInside(p_overhang), \
            f"Cap overhang point {p_overhang} should be inside solid"
    
        # Point outside cap must not be inside solid
        assert not solid.isInside(p_outside), \
            f"Outside point {p_outside} should be outside solid"
    
        # Cap must be wider than U outer width
        assert cap_w > outer_w, \
            f"Cap width {cap_w} must be greater than U outer width {outer_w}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00034256/gpt_generated.stl')
