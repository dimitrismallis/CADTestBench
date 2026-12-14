import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _line_from_points(p1, p2):
        # Returns (A,B,C) for line Ax+By=C
        (x1, y1), (x2, y2) = p1, p2
        A = y2 - y1
        B = x1 - x2
        C = A * x1 + B * y1
        return A, B, C
    
    
    def _normalize(vx, vy):
        n = math.hypot(vx, vy)
        if n == 0:
            return 0.0, 0.0
        return vx / n, vy / n
    
    
    def _offset_line_inward(p1, p2, d, center=(0.0, 0.0)):
        """
        Build an inward-offset line parallel to edge p1->p2 by distance d.
        Inward is determined as the side that is closer to the polygon center.
        Returns (A,B,C) with normalized (A,B) such that distance works.
        """
        A, B, C = _line_from_points(p1, p2)
        # Normalize so sqrt(A^2+B^2)=1 for easy offset by +/-d
        n = math.hypot(A, B)
        A, B, C = A / n, B / n, C / n
    
        cx, cy = center
        # Signed distance from center to original line: s = A*cx + B*cy - C
        s = A * cx + B * cy - C
        # Two candidates for offset: C' = C + d or C - d (since distance shift)
        # Choose the one that makes |A*cx + B*cy - C'| smaller (closer to center)
        C_plus = C + d
        C_minus = C - d
        dist_plus = abs(A * cx + B * cy - C_plus)
        dist_minus = abs(A * cx + B * cy - C_minus)
        C_new = C_plus if dist_plus < dist_minus else C_minus
        return A, B, C_new
    
    
    def _intersect_lines(l1, l2):
        A1, B1, C1 = l1
        A2, B2, C2 = l2
        det = A1 * B2 - A2 * B1
        if abs(det) < 1e-12:
            raise ValueError("Lines are parallel or nearly parallel; cannot intersect.")
        x = (C1 * B2 - C2 * B1) / det
        y = (A1 * C2 - A2 * C1) / det
        return x, y
    
    
    def create_cad() -> cq.Workplane:
        # ----------------------------
        # Parameters (units as given)
        # ----------------------------
        L = 0.75
        W = 0.340821
        H = 0.031444
    
        left_margin = 0.117823
        right_margin = 0.16366
    
        inset = 0.047166  # inward offset for inner trapezoid (hole)
    
        # Tolerances
        TOL_DIM = 1e-4
        TOL_Z = 1e-6
    
        # ----------------------------
        # Step 1: Outer trapezoid sketch + extrude
        # ----------------------------
        x0 = -L / 2.0
        x1 = L / 2.0
        y0 = -W / 2.0
        y1 = W / 2.0
    
        top_left_x = x0 + left_margin
        top_right_x = x1 - right_margin
    
        p_bl = (x0, y0)
        p_br = (x1, y0)
        p_tr = (top_right_x, y1)
        p_tl = (top_left_x, y1)
    
        outer = (
            cq.Workplane("XY")
            .moveTo(*p_bl)
            .lineTo(*p_br)
            .lineTo(*p_tr)
            .lineTo(*p_tl)
            .close()
            .extrude(H)
        )
    
        # --- Debug: Step 1 ---
        s1 = outer.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Outer trapezoid extrude] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected approx ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Outer trapezoid extrude] Volume: {s1.Volume():.9f}")
        print(f"[Step 1 - Outer trapezoid extrude] Faces: {outer.faces().size()} (expected: 6)")
        pass_dim1 = (abs(bb1.xlen - L) < TOL_DIM and abs(bb1.ylen - W) < TOL_DIM and abs(bb1.zlen - H) < TOL_Z)
        print(f"[Step 1 - Outer trapezoid extrude] {'PASS' if pass_dim1 else 'MISMATCH: overall dimensions not as expected'}")
    
        # ----------------------------
        # Step 2: Compute inner trapezoid polygon by offsetting each edge inward
        # (geometric offset via parallel lines + intersection)
        # ----------------------------
        center_xy = (0.0, 0.0)
    
        # Outer edges in CCW order: BL->BR->TR->TL->BL
        e_bottom = (p_bl, p_br)
        e_right = (p_br, p_tr)
        e_top = (p_tr, p_tl)
        e_left = (p_tl, p_bl)
    
        l_bottom = _offset_line_inward(*e_bottom, d=inset, center=center_xy)
        l_right = _offset_line_inward(*e_right, d=inset, center=center_xy)
        l_top = _offset_line_inward(*e_top, d=inset, center=center_xy)
        l_left = _offset_line_inward(*e_left, d=inset, center=center_xy)
    
        ip_br = _intersect_lines(l_bottom, l_right)
        ip_tr = _intersect_lines(l_right, l_top)
        ip_tl = _intersect_lines(l_top, l_left)
        ip_bl = _intersect_lines(l_left, l_bottom)
    
        # --- Debug: Step 2 (2D sanity) ---
        xs = [ip_bl[0], ip_br[0], ip_tr[0], ip_tl[0]]
        ys = [ip_bl[1], ip_br[1], ip_tr[1], ip_tl[1]]
        inner_xlen = max(xs) - min(xs)
        inner_ylen = max(ys) - min(ys)
        print("[Step 2 - Inner trapezoid 2D computed] inner 2D bbox (xlen,ylen): "
              f"({inner_xlen:.6f}, {inner_ylen:.6f}) expected smaller than outer ({L:.6f},{W:.6f})")
        print(f"[Step 2 - Inner trapezoid 2D computed] Points BL{ip_bl} BR{ip_br} TR{ip_tr} TL{ip_tl}")
        pass_inner_smaller = (inner_xlen < L and inner_ylen < W and inner_xlen > 0 and inner_ylen > 0)
        print(f"[Step 2 - Inner trapezoid 2D computed] {'PASS' if pass_inner_smaller else 'MISMATCH: inner polygon not valid/smaller'}")
    
        # ----------------------------
        # Step 3: Create cutter prism from inner trapezoid and cut it from outer
        # ----------------------------
        cutter_h = H + 0.1  # guaranteed through
        cutter = (
            cq.Workplane("XY", origin=(0, 0, -0.05))
            .moveTo(*ip_bl)
            .lineTo(*ip_br)
            .lineTo(*ip_tr)
            .lineTo(*ip_tl)
            .close()
            .extrude(cutter_h)
        )
    
        with_hole = outer.cut(cutter)
    
        # --- Debug: Step 3 ---
        s3 = with_hole.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Cut via cutter solid] BoundingBox (xlen,ylen,zlen): "
              f"({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected approx ({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 3 - Cut via cutter solid] Volume: {s3.Volume():.9f} (should be less than Step 1)")
        print(f"[Step 3 - Cut via cutter solid] Faces total: {with_hole.faces().size()} (expected > 6)")
        print(f"[Step 3 - Cut via cutter solid] Cylindrical faces: {with_hole.faces('%Cylinder').size()} (expected 0)")
        pass_step3 = (
            abs(bb3.xlen - L) < TOL_DIM
            and abs(bb3.ylen - W) < TOL_DIM
            and abs(bb3.zlen - H) < TOL_Z
            and s3.Volume() < s1.Volume()
        )
        print(f"[Step 3 - Cut via cutter solid] {'PASS' if pass_step3 else 'MISMATCH: cut changed outer dims or volume not reduced'}")
    
        # ----------------------------
        # Final object verification
        # ----------------------------
        final = with_hole
        sf = final.val()
        bb = sf.BoundingBox()
    
        # Outer dimensions preserved
        assert abs(bb.xlen - L) < TOL_DIM, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL_DIM, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL_Z, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Z placement check: original extrude from z=0 to z=H should remain after cut
        assert abs(bb.zmin - 0.0) < 1e-5, f"zmin: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - H) < 1e-5, f"zmax: expected ~{H}, got {bb.zmax}"
    
        # Planar-only faces expected
        assert final.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
        )
        assert final.faces("%Plane").size() == final.faces().size(), (
            f"All faces should be planar: planar={final.faces('%Plane').size()}, total={final.faces().size()}"
        )
    
        # Should have more faces than a simple prism (interior cut adds faces)
        assert final.faces().size() > 6, f"Faces: expected > 6 after through-cut, got {final.faces().size()}"
    
        # Volume sanity: less than outer, greater than zero
        outer_area = (L + (L - left_margin - right_margin)) * 0.5 * W
        outer_vol_expected = outer_area * H
        vol_final = sf.Volume()
        assert vol_final > 0, f"Final volume should be > 0, got {vol_final}"
        assert vol_final < outer_vol_expected, (
            f"Final volume should be less than outer volume (~{outer_vol_expected}), got {vol_final}"
        )
    
        # Additional sanity: inner polygon should fit (positive extents)
        assert inner_xlen > 0 and inner_ylen > 0, f"Inner trapezoid extents must be positive, got xlen={inner_xlen}, ylen={inner_ylen}"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00985482/gpt_generated.stl')
