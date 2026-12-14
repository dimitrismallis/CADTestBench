import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _circle_strip_intersection_area(r: float, a: float, y0: float) -> float:
        t1 = max(-r, -a - y0)
        t2 = min(+r, +a - y0)
        if t2 <= t1:
            return 0.0
    
        def F(t: float) -> float:
            return 0.5 * (t * math.sqrt(max(0.0, r * r - t * t)) + (r * r) * math.asin(t / r))
    
        return 2.0 * (F(t2) - F(t1))
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 1.16102
        W = 0.0729
        H = 1.5
    
        hole_d = 0.072899
        hole_r = hole_d / 2.0
    
        x_left = (-L / 2.0) + 0.252909
        x_right = (+L / 2.0) - 0.127776
    
        z_top = H / 2.0
        z_hole_center = z_top - 0.595655
    
        # Slight symmetric Y offset
        y_offset = W * 0.25
        y_left = -y_offset
        y_right = +y_offset
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut two through holes ---
        cutter = (
            cq.Workplane("XY", origin=(0, 0, z_hole_center))
            .pushPoints([(x_left, y_left), (x_right, y_right)])
            .circle(hole_r)
            .extrude(H * 3.0, both=True)
        )
        result = result.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Bounding box center unchanged
        bb_center = solid.CenterOfBoundBox()
        assert abs(bb_center.x) < TOL, f"BB center X: expected ~0, got {bb_center.x}"
        assert abs(bb_center.y) < TOL, f"BB center Y: expected ~0, got {bb_center.y}"
        assert abs(bb_center.z) < TOL, f"BB center Z: expected ~0, got {bb_center.z}"
    
        # Cylindrical faces count
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Volume check accounting for hole overhang beyond plate width
        block_vol = L * W * H
        a = W / 2.0
        area_left = _circle_strip_intersection_area(hole_r, a, y_left)
        area_right = _circle_strip_intersection_area(hole_r, a, y_right)
        expected_vol = block_vol - (area_left + area_right) * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / max(expected_vol, 1e-9) < 0.005, (
            f"Volume: expected ~{expected_vol}, got {actual_vol} (areas=({area_left},{area_right}))"
        )
    
        # Hole verification via point containment sampling at multiple Z values
        z_samples = [-H / 2.0 + 0.1, 0.0, H / 2.0 - 0.1]
        eps = 5e-4
    
        def y_probe_outside_hole(yh: float) -> float:
            # pick a point close to the strip edge on the opposite side of the hole center
            # ensure it's within [-a, +a]
            edge = (-a + eps) if yh > 0 else (a - eps)
            return edge
    
        for (xh, yh) in [(x_left, y_left), (x_right, y_right)]:
            # Along hole axis should be void
            for z in z_samples:
                inside_axis = solid.isInside((xh, yh, z), tolerance=1e-6)
                assert inside_axis is False, (
                    f"Expected void on hole axis at (x={xh}, y={yh}, z={z}); isInside got {inside_axis}"
                )
    
            # Just outside radius in X should be material (still within plate)
            for z in z_samples:
                inside_outside = solid.isInside((xh + hole_r + eps, yh, z), tolerance=1e-6)
                assert inside_outside is True, (
                    f"Expected material just outside hole at (x={xh + hole_r + eps}, y={yh}, z={z}); "
                    f"isInside got {inside_outside}"
                )
    
            # A point in the plate at same X but far in Y (towards opposite edge) should be material
            yp = y_probe_outside_hole(yh)
            # Ensure this point is geometrically outside the hole in Y (distance from hole center > r)
            assert abs(yp - yh) > hole_r, (
                f"Probe point selection invalid: expected |y_probe - yh| > r; got |{yp} - {yh}| <= {hole_r}"
            )
            for z in z_samples:
                inside_far_y = solid.isInside((xh, yp, z), tolerance=1e-6)
                assert inside_far_y is True, (
                    f"Expected material at far-Y probe (x={xh}, y={yp}, z={z}); isInside got {inside_far_y}"
                )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00033093/gpt_generated.stl')
