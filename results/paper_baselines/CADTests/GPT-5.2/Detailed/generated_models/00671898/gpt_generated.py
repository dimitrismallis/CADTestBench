import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    
    def polygon_area(points):
        """Signed area for a closed or open polygon in 2D (x,y)."""
        pts = points[:]
        if pts[0] != pts[-1]:
            pts.append(pts[0])
        a = 0.0
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            a += x0 * y1 - x1 * y0
        return 0.5 * a
    
    
    def polygon_centroid(points):
        """Centroid (Cx, Cy) for a simple polygon in 2D using shoelace formula."""
        pts = points[:]
        if pts[0] != pts[-1]:
            pts.append(pts[0])
    
        a2 = 0.0  # will be 2*A_signed
        cx6 = 0.0
        cy6 = 0.0
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            cross = x0 * y1 - x1 * y0
            a2 += cross
            cx6 += (x0 + x1) * cross
            cy6 += (y0 + y1) * cross
    
        if abs(a2) < 1e-12:
            raise ValueError("Degenerate polygon (area near zero), cannot compute centroid.")
        a = 0.5 * a2
        cx = cx6 / (6.0 * a)
        cy = cy6 / (6.0 * a)
        return cx, cy, a
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters from prompt (units as given) ---
        base_len = 0.676776
        base_width_y = 0.20312  # overall front-view width in Y
    
        # X positions along the base:
        x0 = 0.0
        x_peak1 = 0.102138
        x_trough12 = 0.059507
        x_peak2 = 0.135891
        x_trough23 = 0.05773
        x_peak3 = 0.089704
        x_end = base_len
    
        # Derived absolute x coordinates for peaks/troughs by cumulative sums
        # Layout: start -> peak1 -> trough12 -> peak2 -> trough23 -> peak3 -> end
        x1 = x_peak1
        x2 = x1 + x_trough12
        x3 = x2 + x_peak2
        x4 = x3 + x_trough23
        x5 = x4 + x_peak3
        x6 = x_end
    
        # Heights (Y) for these key points (baseline y=0)
        # Troughs are specified as "at <value>" which we interpret as the local peak/trough height above baseline.
        # The start and end are on the baseline (0).
        y0 = 0.0
        y1 = 0.102138  # peak1 height
        y2 = 0.059507  # trough12 height
        y3 = 0.135891  # peak2 height
        y4 = 0.05773   # trough23 height
        y5 = 0.089704  # peak3 height
        y6 = 0.0
    
        # We'll build the silhouette centered about Y=0 with total "width" = 0.20312.
        # Interpreting that as full vertical span, so half-height offset:
        y_off = base_width_y / 2.0
    
        # 2D closed polygon points in (X, Y) on XY plane:
        # Bottom edge: from (0, -y_off) to (base_len, -y_off)
        # Then up to the ridge line and back to start, forming a single face.
        ridge = [
            (x0, y0 + y_off),
            (x1, y1 + y_off),
            (x2, y2 + y_off),
            (x3, y3 + y_off),
            (x4, y4 + y_off),
            (x5, y5 + y_off),
            (x6, y6 + y_off),
        ]
        bottom = [
            (x6, -y_off),
            (x0, -y_off),
        ]
        profile_pts = ridge + bottom  # closed by .close() in sketching
    
        extrude_h = 0.75
        x_translate = -0.349931
    
        # --- Build model ---
        result = (
            cq.Workplane("XY")
            .moveTo(profile_pts[0][0], profile_pts[0][1])
        )
        for (x, y) in profile_pts[1:]:
            result = result.lineTo(x, y)
        result = result.close().extrude(extrude_h)
        result = result.translate((x_translate, 0, 0))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Basic topology: single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # 2) Bounding box checks:
        # X range should be [x_translate + 0, x_translate + base_len]
        exp_xmin = x_translate + 0.0
        exp_xmax = x_translate + base_len
        assert abs(bb.xmin - exp_xmin) < TOL, f"BB xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < TOL, f"BB xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.xlen - base_len) < TOL, f"BB xlen: expected {base_len}, got {bb.xlen}"
    
        # Y range should be from -y_off to (max height + y_off)
        max_height = max(y0, y1, y2, y3, y4, y5, y6)
        exp_ymin = -y_off
        exp_ymax = max_height + y_off
        exp_ylen = exp_ymax - exp_ymin
        assert abs(bb.ymin - exp_ymin) < TOL, f"BB ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"BB ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"BB ylen: expected {exp_ylen}, got {bb.ylen}"
    
        # Z should be extruded by 0.75 from 0 to 0.75 (since we extrude in +Z from XY plane)
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"BB zmax: expected {extrude_h}, got {bb.zmax}"
        assert abs(bb.zlen - extrude_h) < TOL, f"BB zlen: expected {extrude_h}, got {bb.zlen}"
    
        # 3) Volume check: volume = (2D area) * extrude_h
        # Compute expected area from the same polygon points (pre-translation doesn't change area).
        # Note: ensure positive area magnitude.
        area_signed = polygon_area(profile_pts)
        area = abs(area_signed)
        expected_vol = area * extrude_h
        actual_vol = solid.Volume()
        # Use relative tolerance since units are small
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol > 0 else float("inf")
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # 4) Center-of-mass X check: should equal (centroid_x + translation)
        cx2d, cy2d, a2d = polygon_centroid(profile_pts)
        com = cq.Shape.centerOfMass(solid)
        exp_com_x = cx2d + x_translate
        assert abs(com.x - exp_com_x) < 5e-4, f"COM x: expected {exp_com_x}, got {com.x}"
    
        # 5) Containment sanity: pick a point near the middle of the prism and ensure it's inside
        test_pt = (x_translate + base_len * 0.5, y_off * 0.0, extrude_h * 0.5)
        assert solid.isInside(test_pt, tolerance=1e-6), f"Containment: expected point {test_pt} to be inside solid"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00671898/gpt_generated.stl')
