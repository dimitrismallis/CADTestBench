import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        D = 30.0
        R = D / 2.0
        H = 2.0 * D
        tilt_deg = 35.0
    
        # --- Step 1: Base cylinder (height = 2*diameter) ---
        base = cq.Workplane("XY").cylinder(H, R, centered=True)
    
        # --- Step 2: Compute chord offset to remove 1/3 of volume (area fraction of circle) ---
        target_fraction = 1.0 / 3.0
        target_area = target_fraction * math.pi * R * R
    
        def seg_area_small(d: float) -> float:
            d = max(min(d, R), 0.0)
            return (R * R) * math.acos(d / R) - d * math.sqrt(max(R * R - d * d, 0.0))
    
        lo, hi = 0.0, R
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if seg_area_small(mid) > target_area:
                lo = mid
            else:
                hi = mid
        d = 0.5 * (lo + hi)
    
        # --- Step 3: Angled slice and remove 1/3 material ---
        # Build an effectively half-space cutter using a huge rotated box whose -Y_local face is the cut plane at y=d.
        big = 1000.0
        y_center = d + big / 2.0
        cutter = (
            cq.Workplane("XY")
            .transformed(rotate=cq.Vector(tilt_deg, 0, 0))  # rotate about X
            .center(0, y_center)
            .box(big, big, big, centered=True)
        )
    
        result = base.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        solid = result.val()
        bb = solid.BoundingBox()
    
        # X/Y should stay within original diameter
        assert bb.xlen <= D + TOL, f"X span: expected <= {D}, got {bb.xlen}"
        assert bb.ylen <= D + TOL, f"Y span: expected <= {D}, got {bb.ylen}"
    
        # Z extent will generally be reduced by an angled cut (top/bottom are partially sliced away)
        assert bb.zlen < H - TOL, f"Z length: expected < {H} after angled slice, got {bb.zlen}"
        assert bb.zlen > 0.5 * H, f"Z length: expected > {0.5*H} (not overly truncated), got {bb.zlen}"
    
        # Volume should be ~2/3 of original cylinder volume
        v0 = math.pi * R * R * H
        v = solid.Volume()
        expected_v = (2.0 / 3.0) * v0
        assert abs(v - expected_v) / v0 < 0.01, (
            f"Volume: expected {expected_v:.3f} (2/3 of {v0:.3f}), got {v:.3f}"
        )
    
        # Should retain cylindrical side face(s)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1, got {cyl_faces}"
    
        # Should have an additional planar cut face in addition to existing planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 3, f"Planar faces: expected >=3, got {plane_faces}"
    
        # COM should shift in -Y (since cutter removes +Y_local side)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.5, f"COM X: expected near 0, got {com.x}"
        assert com.y < -0.1, f"COM Y: expected negative, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00036518/gpt_generated.stl')
