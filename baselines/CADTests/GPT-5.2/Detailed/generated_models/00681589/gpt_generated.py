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
        # --- Parameters from prompt ---
        pts = [
            (0.0, 0.07722659),
            (0.01489577, 0.03904715),
            (0.07129721, 0.03904715),
            (0.01778815, 0.01070181),
            (0.05105054, -0.0378901),
            (0.0, -0.0083879),
            (-0.0539429, -0.03470857),
            (-0.02183747, 0.006074),
            (-0.07071871, 0.02429601),
            (-0.01865585, 0.036444),
            (0.0, 0.0772265),  # near-duplicate closing point as given
        ]
        extrude_h = 0.0634998086654784
        scale_factor = 9.711714302145034
    
        # --- Step 1: Create closed star polyline (wire) on XY ---
        wp = cq.Workplane("XY").moveTo(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            wp = wp.lineTo(x, y)
        wp = wp.close()
    
        # --- Step 2: Make a face from the closed wire and extrude to a solid ---
        result = wp.extrude(extrude_h)
    
        # --- Step 3: Uniformly scale the entire solid about origin ---
        scaled_shape = result.val().scale(scale_factor)
        result = cq.Workplane("XY").newObject([scaled_shape])
    
        # --- Final object verification ---
        TOL = 1e-3  # allow for OCCT tolerances & float input
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
    
        xlen_2d = (xmax - xmin)
        ylen_2d = (ymax - ymin)
    
        expected_xlen = xlen_2d * scale_factor
        expected_ylen = ylen_2d * scale_factor
        expected_zlen = extrude_h * scale_factor
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - expected_xlen) < 5 * TOL, (
            f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        )
        assert abs(bb.ylen - expected_ylen) < 5 * TOL, (
            f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        )
        assert abs(bb.zlen - expected_zlen) < 5 * TOL, (
            f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
        )
    
        # Bounding-box center should match scaled 2D bounding-box center from input points.
        # (The points are not guaranteed symmetric about origin, so do not assume 0,0.)
        expected_cx = ((xmin + xmax) / 2.0) * scale_factor
        expected_cy = ((ymin + ymax) / 2.0) * scale_factor
        expected_cz = (extrude_h / 2.0) * scale_factor  # extrusion from z=0 to z=h, then scaled
    
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x - expected_cx) < 5 * TOL, (
            f"CenterOfBoundBox X: expected {expected_cx}, got {cbb.x}"
        )
        assert abs(cbb.y - expected_cy) < 5 * TOL, (
            f"CenterOfBoundBox Y: expected {expected_cy}, got {cbb.y}"
        )
        assert abs(cbb.z - expected_cz) < 5 * TOL, (
            f"CenterOfBoundBox Z: expected {expected_cz}, got {cbb.z}"
        )
    
        # Planar faces parallel to XY: top and bottom
        planar_parallel_xy = result.faces("%Plane").faces("|Z").size()
        assert planar_parallel_xy == 2, (
            f"Planar faces parallel to XY (|Z): expected 2 (top/bottom), got {planar_parallel_xy}"
        )
    
        # Volume check via base face area * height, then scaled by s^3
        unscaled_wp = cq.Workplane("XY").moveTo(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            unscaled_wp = unscaled_wp.lineTo(x, y)
        unscaled_solid = unscaled_wp.close().extrude(extrude_h).val()
    
        base_area = cq.Workplane(obj=unscaled_solid).faces("<Z").val().Area()
        expected_vol_unscaled = base_area * extrude_h
        expected_vol_scaled = expected_vol_unscaled * (scale_factor ** 3)
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol_scaled) / expected_vol_scaled
        assert rel_err < 0.01, (
            f"Volume: expected {expected_vol_scaled}, got {actual_vol}, rel_err={rel_err}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681589/gpt_generated.stl')
