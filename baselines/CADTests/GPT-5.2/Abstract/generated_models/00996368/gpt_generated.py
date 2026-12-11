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
        # --- Parameters ---
        rect_len = 90.0
        rect_w   = 30.0
        thick    = 12.0
    
        semi_len = (2.0 / 3.0) * rect_len
        protrude = 16.0
    
        # Rectangle bounds (centered)
        x_min = -rect_len / 2.0
        x_max =  rect_len / 2.0
        y_min = -rect_w / 2.0
        y_attach = rect_w / 2.0
        y_outer  = y_attach + protrude
    
        # Semi-hex attaches to +Y long edge starting at x_min and spanning semi_len
        x0 = x_min
        x1 = x_min + semi_len
    
        inset = semi_len * 0.18
        xa = x0 + inset
        xb = x1 - inset
        assert xa < xb, "Inset too large; outer edge would invert"
    
        # --- Step 1: Composite 2D outline as one closed wire ---
        # CCW path: rectangle with a trapezoid-like semi-hex protrusion along the top edge
        result = (
            cq.Workplane("XY")
            .moveTo(x_min, y_min)          # bottom-left
            .lineTo(x_max, y_min)          # bottom-right
            .lineTo(x_max, y_attach)       # top-right
            .lineTo(x1, y_attach)          # to attachment end
            .lineTo(xb, y_outer)           # angled out
            .lineTo(xa, y_outer)           # outer edge
            .lineTo(x0, y_attach)          # angled back to attachment start (x0==x_min)
            .close()                       # closes to bottom-left
            .extrude(thick)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - rect_len) < TOL, f"Overall X length: expected {rect_len}, got {bb.xlen}"
        expected_y = rect_w + protrude
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - thick) < TOL, f"Overall Z length: expected {thick}, got {bb.zlen}"
    
        assert abs(bb.xmin - x_min) < TOL, f"X min: expected {x_min}, got {bb.xmin}"
        assert abs(bb.xmax - x_max) < TOL, f"X max: expected {x_max}, got {bb.xmax}"
        assert abs(bb.ymin - y_min) < TOL, f"Y min: expected {y_min}, got {bb.ymin}"
        assert abs(bb.ymax - y_outer) < TOL, f"Y max: expected {y_outer}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thick) < TOL, f"Z max: expected {thick}, got {bb.zmax}"
    
        # Volume: rectangle + trapezoid protrusion, all times thickness
        rect_area = rect_len * rect_w
        base1 = semi_len
        base2 = (xb - xa)                # = semi_len - 2*inset
        trap_area = 0.5 * (base1 + base2) * protrude
        expected_vol = (rect_area + trap_area) * thick
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar, got planes={result.faces('%Plane').size()} total={result.faces().size()}"
        )
        assert result.faces("|Z").size() == 2, f"Faces parallel to XY (|Z): expected 2, got {result.faces('|Z').size()}"
    
        # Center of mass: compute expected (x,y) from area-weighted centroid of 2D regions
        # Rectangle centroid: (0,0)
        rect_cx, rect_cy = 0.0, 0.0
    
        # Trapezoid centroid:
        # x centroid lies on symmetry axis of trapezoid in X: midpoint of x0..x1
        trap_cx = 0.5 * (x0 + x1)
        # y centroid measured from its base at y_attach: h * (2*b2 + b1) / (3*(b1+b2))
        # where b1=base at y_attach, b2=top at y_outer, h=protrude
        trap_cy = y_attach + protrude * (2.0 * base2 + base1) / (3.0 * (base1 + base2))
    
        total_area = rect_area + trap_area
        exp_cx = (rect_area * rect_cx + trap_area * trap_cx) / total_area
        exp_cy = (rect_area * rect_cy + trap_area * trap_cy) / total_area
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - exp_cx) < 0.05, f"Center of mass X: expected {exp_cx:.4f}, got {com.x:.4f}"
        assert abs(com.y - exp_cy) < 0.05, f"Center of mass Y: expected {exp_cy:.4f}, got {com.y:.4f}"
        assert abs(com.z - (thick / 2.0)) < TOL, f"Center of mass Z: expected {thick/2.0}, got {com.z}"
    
        # Protrusion exists inside its span
        test_x = x_min + 0.5 * semi_len
        test_y = y_attach + 0.7 * protrude
        assert solid.isInside((test_x, test_y, thick / 2.0), tolerance=1e-6), (
            f"Protrusion presence: expected inside at (x={test_x}, y={test_y}), got outside"
        )
        # No protrusion beyond its span
        outside_x = x1 + 0.5 * (x_max - x1)
        outside_y = y_attach + 0.5 * protrude
        assert not solid.isInside((outside_x, outside_y, thick / 2.0), tolerance=1e-6), (
            f"No-protrusion region: expected outside at (x={outside_x}, y={outside_y}), got inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00996368/gpt_generated.stl')
