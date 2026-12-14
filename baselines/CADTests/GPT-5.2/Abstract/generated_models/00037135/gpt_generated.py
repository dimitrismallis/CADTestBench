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
        # --- Parameters (mm) ---
        total_w = 120.0          # overall width (X)
        total_h = 80.0           # overall height (Y)
        leg_w = 20.0             # thickness of each vertical leg in X
        crossbar_h = 20.0        # thickness of crossbar in Y
        crossbar_yc = 10.0       # crossbar center Y position (resembles lowercase 'h')
        thickness = 30.0         # extrusion thickness in Z
    
        assert 2 * leg_w < total_w, "Invalid: legs overlap"
        assert crossbar_h < total_h, "Invalid: crossbar taller than overall height"
        assert abs(crossbar_yc) <= (total_h - crossbar_h) / 2 + 1e-9, "Invalid: crossbar outside profile"
    
        # --- Step 1: Sketch an 'h' shape on the XY plane (Sketch API) ---
        xl = -total_w / 2 + leg_w / 2
        xr =  total_w / 2 - leg_w / 2
        crossbar_w = total_w - 2 * leg_w
    
        h_sketch = (
            cq.Sketch()
            .push([(xl, 0)])
            .rect(leg_w, total_h, mode="a")
            .push([(xr, 0)])
            .rect(leg_w, total_h, mode="a")
            .push([(0, crossbar_yc)])
            .rect(crossbar_w, crossbar_h, mode="a")
        )
    
        # --- Step 2: Extrude along +Z to form a bench-like solid ---
        result = cq.Workplane("XY").placeSketch(h_sketch).extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - total_w) < TOL, f"Overall X: expected {total_w}, got {bb.xlen}"
        assert abs(bb.ylen - total_h) < TOL, f"Overall Y: expected {total_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Volume: extruded area * thickness (crossbar spans between legs so no overlap)
        area_leg = leg_w * total_h
        area_cb = crossbar_w * crossbar_h
        expected_area = 2.0 * area_leg + area_cb
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Center expectations:
        # X should be centered by symmetry, Y is shifted due to crossbar_yc, Z is mid-thickness.
        expected_cx = 0.0
        expected_cy = (area_cb * crossbar_yc + 2.0 * area_leg * 0.0) / expected_area
        expected_cz = thickness / 2.0
    
        c = solid.Center()
        assert abs(c.x - expected_cx) < TOL, f"Center X: expected {expected_cx}, got {c.x}"
        assert abs(c.y - expected_cy) < TOL, f"Center Y: expected {expected_cy}, got {c.y}"
        assert abs(c.z - expected_cz) < TOL, f"Center Z: expected {expected_cz}, got {c.z}"
    
        # Planar faces for extruded H:
        # Profile outer boundary has 12 edges -> 12 vertical faces + top/bottom = 14 planar faces.
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 14, f"Planar face count: expected 14 (12 sides + top/bottom), got {planar_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Feature presence via point containment:
        outside_pt = (0, total_h / 2 - 5.0, thickness / 2)
        assert not solid.isInside(outside_pt, tolerance=1e-6), (
            f"Expected central upper gap to be empty at {outside_pt}, but point is inside solid"
        )
        inside_left = (xl, total_h / 2 - 5.0, thickness / 2)
        assert solid.isInside(inside_left, tolerance=1e-6), (
            f"Expected point inside left leg at {inside_left}, but point is outside solid"
        )
        inside_cb = (0, crossbar_yc, thickness / 2)
        assert solid.isInside(inside_cb, tolerance=1e-6), (
            f"Expected point inside crossbar at {inside_cb}, but point is outside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00037135/gpt_generated.stl')
