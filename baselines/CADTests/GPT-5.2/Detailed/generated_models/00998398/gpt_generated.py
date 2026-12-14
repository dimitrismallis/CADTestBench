import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    
    def polygon_area(pts):
        # Shoelace formula (pts in order, not repeated)
        x = [p[0] for p in pts]
        y = [p[1] for p in pts]
        n = len(pts)
        s = 0.0
        for i in range(n):
            j = (i + 1) % n
            s += x[i] * y[j] - x[j] * y[i]
        return abs(s) * 0.5
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (given) ---
        extrude_len = 0.75
        mid_length = 0.234841
        bottom_length = 0.11742
        mid_height = 0.280088  # not used in vertex definition (provided but unused)
        top_height = 0.204477
        bottom_height = 0.279461
        mid_shift = 0.004644
        bottom_shift = 0.002349
    
        # --- Step 1: Define irregular pentagon vertices in XY plane (order around perimeter) ---
        top_v = (0.0, top_height)
        mid_left_v = (-mid_length / 2.0 + mid_shift, 0.0)
        bottom_left_v = (-bottom_length / 2.0 + bottom_shift, -bottom_height)
        bottom_right_v = (bottom_length / 2.0 + bottom_shift, -bottom_height)
        mid_right_v = (mid_length / 2.0 + mid_shift, 0.0)
    
        pts = [top_v, mid_left_v, bottom_left_v, bottom_right_v, mid_right_v]
    
        # --- Step 2: Create face and extrude to prism ---
        result = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .close()
            .extrude(extrude_len)
        )
    
        # --- Final object verification ---
        TOL = 1e-4  # geometry is small; keep tolerance tight but realistic
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected XY extents from given vertices
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        exp_xmin, exp_xmax = min(xs), max(xs)
        exp_ymin, exp_ymax = min(ys), max(ys)
    
        assert abs(bb.xmin - exp_xmin) < TOL, f"X min: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < TOL, f"X max: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < TOL, f"Y min: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"Y max: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_len) < TOL, f"Z max: expected {extrude_len}, got {bb.zmax}"
    
        # Single solid, and only two planar faces parallel to XY (top/bottom)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("|Z").size() == 2, f"Faces parallel to XY (|Z): expected 2 (top/bottom), got {result.faces('|Z').size()}"
    
        # Lateral faces: 5 planar faces perpendicular to XY (normals in XY, so faces are #Z)
        assert result.faces("#Z").size() == 5, f"Side faces (#Z): expected 5, got {result.faces('#Z').size()}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume = polygon area * extrude length (within tolerance)
        base_area = polygon_area(pts)
        exp_vol = base_area * extrude_len
        got_vol = solid.Volume()
        assert exp_vol > 0, f"Expected positive volume, computed {exp_vol}"
        assert abs(got_vol - exp_vol) / exp_vol < 2e-3, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Top and bottom face areas should match base area
        top_face = result.faces(">Z").val()
        bot_face = result.faces("<Z").val()
        assert abs(top_face.Area() - base_area) / base_area < 2e-3, f"Top face area: expected {base_area}, got {top_face.Area()}"
        assert abs(bot_face.Area() - base_area) / base_area < 2e-3, f"Bottom face area: expected {base_area}, got {bot_face.Area()}"
    
        # Containment sanity checks
        # Choose a point near centroid in XY, mid Z, should be inside.
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        inside_pt = (cx, cy, extrude_len / 2.0)
        assert solid.isInside(inside_pt, tolerance=1e-7), f"Containment: expected point {inside_pt} to be inside solid"
    
        # A point clearly below the bottom face should be outside
        outside_pt = (0.0, -bottom_height - 0.01, extrude_len / 2.0)
        assert not solid.isInside(outside_pt, tolerance=1e-7), f"Containment: expected point {outside_pt} to be outside solid"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998398/gpt_generated.stl')
