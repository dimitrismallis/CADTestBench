import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        r = 10.0
        d = 2 * r        # diameter = 20
        h = 2 * d        # height = 40
    
        # --- Step 1: Create the base cylinder ---
        cylinder = cq.Workplane("XY").cylinder(h, r)
    
        # --- Debug: Step 1 ---
        bb = cylinder.val().BoundingBox()
        vol_cyl = cylinder.val().Volume()
        expected_vol = math.pi * r**2 * h
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Cylinder] Volume: {vol_cyl:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Cylinder] Faces: {cylinder.faces().size()} (expected: 3)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen-2*r)<0.01 and abs(bb.zlen-h)<0.01 else 'MISMATCH'}")
    
        # --- Step 2: Find the cut plane offset K to remove exactly 1/3 ---
        #
        # Cylinder centered at origin, z in [-h/2, +h/2], radius r.
        # Cut plane: h*x - 2*r*z = K  (normal direction: (h, 0, -2r))
        # Removed region: h*x - 2*r*z > K
        # At each z-slice, removed area = segment right of x_chord = (K + 2*r*z) / h
    
        def segment_area_right_of(x_chord, radius):
            """Area of circular segment to the RIGHT of chord at x=x_chord."""
            if x_chord >= radius:
                return 0.0
            if x_chord <= -radius:
                return math.pi * radius**2
            return radius**2 * math.acos(x_chord / radius) - x_chord * math.sqrt(radius**2 - x_chord**2)
    
        def volume_removed_K(K, r, h, n=20000):
            """Volume removed by plane h*x - 2*r*z = K."""
            total = 0.0
            dz = h / n
            for i in range(n):
                z = -h/2.0 + (i + 0.5) * dz
                x_chord = (K + 2.0 * r * z) / h
                total += segment_area_right_of(x_chord, r) * dz
            return total
    
        target_vol = expected_vol / 3.0
    
        # Find proper K bounds: need K_high where volume < target
        # At K=0: volume = half. Increase K until volume < target.
        K_test = 0.0
        while volume_removed_K(K_test, r, h) > target_vol:
            K_test += 10.0
        K_high = K_test
        K_low  = K_test - 10.0
    
        v_low  = volume_removed_K(K_low,  r, h)
        v_high = volume_removed_K(K_high, r, h)
        print(f"\n[Step 2 - Cut plane] Target removal volume: {target_vol:.3f}")
        print(f"[Step 2 - Cut plane] K bracket: [{K_low:.2f}, {K_high:.2f}]")
        print(f"[Step 2 - Cut plane] Volume at K_low={K_low:.1f}: {v_low:.3f}")
        print(f"[Step 2 - Cut plane] Volume at K_high={K_high:.1f}: {v_high:.3f}")
        print(f"[Step 2 - Cut plane] Bracket valid: {'PASS' if v_low > target_vol > v_high else 'MISMATCH'}")
    
        # Binary search
        for _ in range(100):
            K_mid = (K_low + K_high) / 2.0
            v = volume_removed_K(K_mid, r, h)
            if v > target_vol:
                K_low = K_mid
            else:
                K_high = K_mid
    
        K = (K_low + K_high) / 2.0
        v_check = volume_removed_K(K, r, h)
        print(f"[Step 2 - Cut plane] Solved K = {K:.6f}")
        print(f"[Step 2 - Cut plane] Volume removed: {v_check:.3f} (target: {target_vol:.3f})")
        print(f"[Step 2 - Cut plane] Error: {abs(v_check - target_vol):.4f}")
        print(f"[Step 2 - Cut plane] {'PASS' if abs(v_check - target_vol) < 1.0 else 'MISMATCH'}")
    
        # Plane: h*x - 2*r*z = K
        # Unnormalized normal: n_raw = (h, 0, -2r)
        # norm_len^2 = h^2 + (2r)^2
        norm_len_sq = h**2 + (2*r)**2   # = 1600 + 400 = 2000
        norm_len    = math.sqrt(norm_len_sq)
        nx = h / norm_len
        nz = -2*r / norm_len
    
        # Signed distance from origin to plane along normal:
        # plane: n_raw . (x,y,z) = K  =>  distance = K / norm_len
        dist = K / norm_len
        print(f"[Step 2 - Cut plane] Signed distance from origin to plane: {dist:.4f}")
        print(f"[Step 2 - Cut plane] Normal direction: ({nx:.4f}, 0, {nz:.4f})")
    
        # --- Step 3: Build the cutting solid ---
        #
        # We build a large box whose -X face sits at x=0 (occupies x >= 0).
        # Then:
        #   1. Rotate about Y axis by angle alpha = atan2(2r, h) so the box's
        #      +X direction aligns with the plane normal (nx, 0, nz).
        #   2. Translate by dist * (nx, 0, nz) to move the face onto the cut plane.
        #
        # Rotation about Y by alpha: new +X = (cos(alpha), 0, -sin(alpha))
        # We want new +X = (nx, 0, nz) = (h/norm, 0, -2r/norm)
        # cos(alpha) = h/norm, -sin(alpha) = -2r/norm => sin(alpha) = 2r/norm
        # alpha = atan2(2r, h)
        alpha_rad = math.atan2(2*r, h)
        alpha_deg = math.degrees(alpha_rad)
        print(f"[Step 3 - Cutter] Rotation about Y: {alpha_deg:.4f} deg")
    
        big = 6.0 * r  # generous size to fully cover cylinder
    
        # Box: x from 0 to big (face at x=0), y and z centered
        # After rotation about Y by alpha_deg, the face at x=0 stays at origin.
        # The box extends in direction (nx, 0, nz).
        # Then translate by dist along (nx, 0, nz).
        tx = dist * nx
        tz = dist * nz
        print(f"[Step 3 - Cutter] Translation: ({tx:.4f}, 0, {tz:.4f})")
    
        cutter = (
            cq.Workplane("XY")
            .box(big, 2*big, 2*big, centered=(False, True, True))
            .rotate((0, 0, 0), (0, 1, 0), alpha_deg)
            .translate((tx, 0.0, tz))
        )
    
        # --- Debug: Step 3 ---
        bb_cut = cutter.val().BoundingBox()
        print(f"[Step 3 - Cutter] BoundingBox: "
              f"x=[{bb_cut.xmin:.2f},{bb_cut.xmax:.2f}], "
              f"z=[{bb_cut.zmin:.2f},{bb_cut.zmax:.2f}]")
    
        # Verify: a point clearly in the removed region (h*x - 2*r*z > K at z=0: x > K/h)
        x_removed = K/h + 2.0
        test_in  = cutter.val().isInside((x_removed, 0.0, 0.0))
        # A point clearly in the kept region: x < K/h - 2.0 at z=0
        x_kept   = K/h - 2.0
        test_out = cutter.val().isInside((x_kept, 0.0, 0.0))
        print(f"[Step 3 - Cutter] Removed point ({x_removed:.2f},0,0) inside cutter: {test_in} (expected True)")
        print(f"[Step 3 - Cutter] Kept point ({x_kept:.2f},0,0) inside cutter: {test_out} (expected False)")
        print(f"[Step 3 - Cutter] {'PASS' if test_in and not test_out else 'MISMATCH: cutter placement wrong'}")
    
        # --- Step 4: Subtract the cutter from the cylinder ---
        result = cylinder.cut(cutter)
    
        # --- Debug: Step 4 ---
        bb_res  = result.val().BoundingBox()
        vol_res = result.val().Volume()
        expected_remaining = expected_vol - target_vol
        print(f"\n[Step 4 - After cut] BoundingBox: x={bb_res.xlen:.3f}, y={bb_res.ylen:.3f}, z={bb_res.zlen:.3f}")
        print(f"[Step 4 - After cut] Volume: {vol_res:.3f}")
        print(f"[Step 4 - After cut] Expected remaining: {expected_remaining:.3f}")
        print(f"[Step 4 - After cut] Volume error: {abs(vol_res - expected_remaining):.3f}")
        print(f"[Step 4 - After cut] Faces: {result.faces().size()}")
        print(f"[Step 4 - After cut] Planar faces: {result.faces('%Plane').size()}")
        print(f"[Step 4 - After cut] Cylindrical faces: {result.faces('%Cylinder').size()}")
        vol_frac = vol_res / expected_vol
        print(f"[Step 4 - After cut] Volume fraction: {vol_frac:.4f} (expected: {2/3:.4f})")
        print(f"[Step 4 - After cut] Volume {'PASS' if abs(vol_res - expected_remaining)/expected_vol < 0.02 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL     = 0.5
        VOL_TOL = 0.02
    
        bb_final  = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # 1. Y extent = full diameter
        assert abs(bb_final.ylen - 2*r) < TOL, \
            f"Y extent: expected {2*r:.2f}, got {bb_final.ylen:.2f}"
    
        # 2. Z extent = full height
        assert abs(bb_final.zlen - h) < TOL, \
            f"Z extent: expected {h:.2f}, got {bb_final.zlen:.2f}"
    
        # 3. Volume = 2/3 of cylinder
        expected_final_vol = (2.0 / 3.0) * expected_vol
        assert abs(vol_final - expected_final_vol) / expected_final_vol < VOL_TOL, \
            f"Volume: expected ~{expected_final_vol:.2f} (2/3 of cylinder), got {vol_final:.2f}"
    
        # 4. Face count >= 4
        face_count = result.faces().size()
        assert face_count >= 4, \
            f"Face count: expected >= 4 after angled cut, got {face_count}"
    
        # 5. At least one planar face
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 1, \
            f"Planar faces: expected >= 1, got {planar_faces}"
    
        # 6. At least one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, \
            f"Cylindrical faces: expected >= 1, got {cyl_faces}"
    
        # 7. Point in kept region should be inside
        kept_point = (K/h - 2.0, 0.0, 0.0)
        assert result.val().isInside(kept_point), \
            f"Point {kept_point} should be inside the kept region"
    
        # 8. Point in removed region should NOT be inside
        removed_point = (K/h + 2.0, 0.0, 0.0)
        assert not result.val().isInside(removed_point), \
            f"Point {removed_point} should be outside (in removed region)"
    
        # 9. Single connected solid
        solids_count = result.solids().size()
        assert solids_count == 1, \
            f"Expected 1 solid, got {solids_count}"
    
        print(f"\n[Final verification] All assertions PASSED")
        print(f"[Final verification] r={r}, d={d}, h={h} (h=2*d: {'YES' if h==2*d else 'NO'})")
        print(f"[Final verification] Volume remaining: {vol_final:.3f} ({vol_final/expected_vol*100:.1f}%)")
        print(f"[Final verification] Volume removed:   {expected_vol-vol_final:.3f} ({(expected_vol-vol_final)/expected_vol*100:.1f}%)")
        print(f"[Final verification] K={K:.4f}, dist={dist:.4f}, alpha={alpha_deg:.4f} deg")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00036518/gpt_generated.stl')
