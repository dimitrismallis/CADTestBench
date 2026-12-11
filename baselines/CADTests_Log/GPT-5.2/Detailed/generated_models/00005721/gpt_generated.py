import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 1.5
        W = 0.73113
        T = 0.00472
        TOL = 1e-3
    
        def triangle_wp(A, B, C):
            return (
                cq.Workplane("XY")
                .moveTo(*A)
                .lineTo(*B)
                .lineTo(*C)
                .close()
            )
    
        def angle_at(p, q, r):
            """Angle at point p for triangle p-q-r in degrees."""
            v1 = (q[0] - p[0], q[1] - p[1])
            v2 = (r[0] - p[0], r[1] - p[1])
            dot = v1[0] * v2[0] + v1[1] * v2[1]
            m1 = math.hypot(*v1)
            m2 = math.hypot(*v2)
            c = max(-1.0, min(1.0, dot / (m1 * m2)))
            return math.degrees(math.acos(c))
    
        # --- Step 1: Choose vertices with required spans and an obtuse angle at the upward vertex ---
        B = (-L / 2, -W / 2)   # bottom-left
        C = ( L / 2, -W / 2)   # bottom-right
    
        # Search for an A.x that makes the top (upward) angle obtuse while keeping ymax = +W/2.
        Ay = W / 2
        chosen = None
        # Try values approaching +L/2; this increases the top angle.
        for Ax in [0.0, 0.2, 0.4, 0.55, 0.65, 0.70, 0.72, 0.735, 0.742, 0.745, 0.748]:
            A_try = (Ax, Ay)
            ang = angle_at(A_try, B, C)
            # Keep A inside the X-span to preserve overall bbox = L (still driven by B/C anyway)
            if ang > 90.0:
                chosen = (A_try, ang)
                break
    
        # Fallback (should not happen with the list above)
        if chosen is None:
            A = (0.74, Ay)
            angleA_deg = angle_at(A, B, C)
        else:
            A, angleA_deg = chosen
    
        # Debug solid (fresh workplane so we don't consume the final profile)
        tmp_solid = triangle_wp(A, B, C).extrude(0.001)
    
        # --- Debug: Step 1 ---
        bb1 = tmp_solid.val().BoundingBox()
        print(f"[Step 1 - Triangle profile] Target spans: L={L}, W={W}")
        print(f"[Step 1 - Triangle profile] Points: A{A}, B{B}, C{C}")
        print(f"[Step 1 - Triangle profile] Angle at A (upward vertex): {angleA_deg:.2f} deg (expected > 90 deg)")
        print(f"[Step 1 - Triangle profile] BB (thin extrude): xlen={bb1.xlen:.5f}, ylen={bb1.ylen:.5f}, zlen={bb1.zlen:.5f}")
        print(
            f"[Step 1 - Triangle profile] PASS/MISMATCH: "
            f"{'PASS' if abs(bb1.xlen - L) < 1e-3 and abs(bb1.ylen - W) < 1e-3 and angleA_deg > 90 else 'MISMATCH: spans or obtuse angle not met'}"
        )
    
        # --- Step 2: Extrude to thickness T and center in Z ---
        result = triangle_wp(A, B, C).extrude(T).translate((0, 0, -T / 2))
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_area = 0.5 * L * W
        expected_vol = expected_area * T
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb2.xlen:.5f}, ylen={bb2.ylen:.5f}, zlen={bb2.zlen:.5f}")
        print(f"[Step 2 - Extrude] Expected BB: xlen~{L:.5f}, ylen~{W:.5f}, zlen~{T:.5f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.10f}, expected ~{expected_vol:.10f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected 5)")
        print(
            f"[Step 2 - Extrude] PASS/MISMATCH: "
            f"{'PASS' if abs(bb2.xlen-L) < 1e-3 and abs(bb2.ylen-W) < 1e-3 and abs(bb2.zlen-T) < 1e-3 else 'MISMATCH: overall dimensions'}"
        )
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X span: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y span: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Centering
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"Center X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"Center Y: expected ~0, got {cbb.y}"
        assert abs(cbb.z) < TOL, f"Center Z: expected ~0, got {cbb.z}"
    
        # Topology
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 5, f"Faces: expected 5, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume
        rel_err = abs(solid.Volume() - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {solid.Volume()} (rel err {rel_err:.3%})"
    
        # Orientation: a vertex at +Y means ymax = +W/2
        assert abs(bb.ymax - (W / 2)) < TOL, f"Max Y: expected {W/2}, got {bb.ymax}"
        assert abs(bb.ymin - (-W / 2)) < TOL, f"Min Y: expected {-W/2}, got {bb.ymin}"
    
        # Obtuse check at the upward vertex
        assert angleA_deg > 90.0, f"Obtuse check: expected angle at upward vertex > 90 deg, got {angleA_deg:.2f} deg"
    
        # Scalene check (side lengths not all equal; verify at least two differ significantly)
        AB = math.hypot(B[0]-A[0], B[1]-A[1])
        AC = math.hypot(C[0]-A[0], C[1]-A[1])
        BC = math.hypot(C[0]-B[0], C[1]-B[1])
        assert (abs(AB-AC) > 1e-3) and (abs(AB-BC) > 1e-3) and (abs(AC-BC) > 1e-3), \
            f"Scalene check: side lengths not all distinct. AB={AB}, AC={AC}, BC={BC}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00005721/gpt_generated.stl')
