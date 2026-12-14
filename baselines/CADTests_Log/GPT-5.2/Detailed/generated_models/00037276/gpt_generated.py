import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters and circle placement ---
        D_big = 0.485133
        D_small = 0.157385
        total_len = 0.993343
        width = 0.243343
    
        R = D_big / 2.0
        r = D_small / 2.0
    
        # As described in prompt: separation computed as difference between total length and sum of radii
        d = total_len - (R + r)
    
        C1 = (0.0, 0.0)
        C2 = (d, 0.0)
    
        print("[Step 1 - Params] D_big=", D_big, "D_small=", D_small, "width=", width)
        print(f"[Step 1 - Params] R={R:.6f}, r={r:.6f}, total_len={total_len:.6f}, computed center distance d={d:.6f}")
        print(f"[Step 1 - Params] Expected d approx D_big={D_big:.6f} (loose requirement)")
        print(f"[Step 1 - Params] {'PASS' if abs(d - D_big) / D_big < 0.25 else 'MISMATCH: d not close to big diameter (prompt formula dominates)'}")
    
        # --- Step 2: Compute external tangent points between circles ---
        m = (R - r) / d
        m_clamped = max(-1.0, min(1.0, m))
        s = math.sqrt(max(0.0, 1.0 - m_clamped**2))
    
        P1_up = (R * m_clamped, R * s)
        P1_dn = (R * m_clamped, -R * s)
        P2_up = (d + r * m_clamped, r * s)
        P2_dn = (d + r * m_clamped, -r * s)
    
        print(f"[Step 2 - Tangency] m={m:.6f} (clamped {m_clamped:.6f}), s={s:.6f}")
        print(f"[Step 2 - Tangency] P1_up={P1_up}, P1_dn={P1_dn}")
        print(f"[Step 2 - Tangency] P2_up={P2_up}, P2_dn={P2_dn}")
    
        def dist(a, b):
            return math.hypot(a[0] - b[0], a[1] - b[1])
    
        e1u = dist(P1_up, C1) - R
        e1d = dist(P1_dn, C1) - R
        e2u = dist(P2_up, C2) - r
        e2d = dist(P2_dn, C2) - r
        print(f"[Step 2 - Tangency] Radius errors: big(up)={e1u:.3e}, big(dn)={e1d:.3e}, small(up)={e2u:.3e}, small(dn)={e2d:.3e}")
        print(f"[Step 2 - Tangency] {'PASS' if max(abs(e1u),abs(e1d),abs(e2u),abs(e2d)) < 1e-6 else 'MISMATCH: tangent points not on circles'}")
    
        # --- Step 3: Build the closed 2D wire (belt/chain outline) ---
        wp = cq.Workplane("XY")
        wire_wp = (
            wp
            .moveTo(P1_up[0], P1_up[1])
            .threePointArc((-R, 0.0), (P1_dn[0], P1_dn[1]))      # big outer arc (left side)
            .lineTo(P2_dn[0], P2_dn[1])                          # lower tangent
            .threePointArc((d + r, 0.0), (P2_up[0], P2_up[1]))   # small outer arc (right side)
            .lineTo(P1_up[0], P1_up[1])
            .close()
        )
    
        wire_obj = wire_wp.wire().val()
        face_obj = cq.Face.makeFromWires(wire_obj)
        result2d = cq.Workplane("XY").add(face_obj)
    
        # --- Debug: Step 3 ---
        bb2 = face_obj.BoundingBox()
        print(f"[Step 3 - 2D Face] BoundingBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f} (expect zlen ~ 0)")
        print(f"[Step 3 - 2D Face] Area={face_obj.Area():.6f}")
        print(f"[Step 3 - 2D Face] Faces selected={result2d.faces().size()} (expect 1)")
        print(f"[Step 3 - 2D Face] Expected xlen~total_len={total_len:.6f}, ylen~D_big={D_big:.6f}")
        print(f"[Step 3 - 2D Face] {'PASS' if result2d.faces().size()==1 and abs(bb2.xlen-total_len)<1e-6 and abs(bb2.ylen-D_big)<1e-6 else 'MISMATCH: face extents not as expected'}")
    
        # --- Step 4: Extrude to 3D width ---
        result = result2d.extrude(width)
    
        # --- Debug: Step 4 ---
        solid = result.val()
        bb = solid.BoundingBox()
        print(f"[Step 4 - Extrude] BoundingBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} (expect zlen ~ {width:.6f})")
        print(f"[Step 4 - Extrude] Volume={solid.Volume():.6f}")
        print(f"[Step 4 - Extrude] Faces={result.faces().size()}, Edges={result.edges().size()}")
        cyl_faces = result.faces('%Cylinder').size()
        print(f"[Step 4 - Extrude] Cylindrical faces={cyl_faces} (expect >=2 due to circular arcs extrusion)")
        print(f"[Step 4 - Extrude] {'PASS' if abs(bb.zlen - width) < 1e-6 and cyl_faces >= 2 else 'MISMATCH: extrusion thickness or curvature faces unexpected'}")
    
        # --- Final object verification ---
        TOL = 5e-4
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Thickness
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - width) < 1e-4, f"Z thickness: expected {width}, got {bb.zlen}"
    
        # Overall extents:
        # X should span from leftmost of big circle (-R) to rightmost of small circle (d+r) => length = d+r+R = total_len
        assert abs(bb.xlen - total_len) < 1e-4, f"X length: expected {total_len}, got {bb.xlen}"
        assert abs(bb.xmin - (-R)) < TOL, f"Xmin: expected ~{-R}, got {bb.xmin}"
        assert abs(bb.xmax - (d + r)) < TOL, f"Xmax: expected ~{d + r}, got {bb.xmax}"
    
        # Y should be governed by the largest radius (big circle), i.e. +/- R
        assert abs(bb.ylen - D_big) < 1e-4, f"Y length: expected {D_big}, got {bb.ylen}"
        assert abs(bb.ymax - R) < TOL, f"Ymax: expected ~{R}, got {bb.ymax}"
        assert abs(bb.ymin + R) < TOL, f"Ymin: expected ~{-R}, got {bb.ymin}"
    
        # Volume consistency: V = A * width
        expected_vol = face_obj.Area() * width
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 1e-3, f"Volume mismatch: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Cylindrical faces (from extruded arcs)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces from extruded arcs, got {cyl_faces}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00037276/gpt_generated.stl')
