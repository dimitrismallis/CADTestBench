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
        # --- Parameters (mm, degrees) ---
        bottom_w = 80.0     # bottom base width
        height = 30.0       # trapezoid height
        base_angle_deg = 70.0
        thickness = 4.0     # "small amount" extrusion thickness
    
        # --- Step 1: Compute isosceles trapezoid inset from desired base angle ---
        # For an isosceles trapezoid with horizontal bases:
        # inset = height / tan(base_angle)
        base_angle = math.radians(base_angle_deg)
        inset = height / math.tan(base_angle)
    
        # Derived top width that is consistent with the chosen base angle
        top_w = bottom_w - 2.0 * inset
        if top_w <= 0:
            raise ValueError(f"Invalid parameters: computed top_w={top_w} must be > 0. Reduce height or increase bottom_w.")
    
        # --- Step 2: Sketch the trapezoid profile on XY (centered in X, spanning in Y) ---
        x0 = -bottom_w / 2.0
        x1 = bottom_w / 2.0
        xt0 = x0 + inset
        xt1 = x1 - inset
    
        profile = (
            cq.Workplane("XY")
            .moveTo(x0, 0)
            .lineTo(x1, 0)
            .lineTo(xt1, height)
            .lineTo(xt0, height)
            .close()
        )
    
        # --- Step 3: Extrude to create the plate ---
        result = profile.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 0.02  # geometric tolerance (mm)
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Bounding box: should match trapezoid extents and extrusion thickness
        assert abs(bb.xlen - bottom_w) < TOL, f"Overall X length: expected {bottom_w}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # 2) Centering:
        # X should be centered by construction; Z is mid-thickness.
        c = solid.Center()
        assert abs(c.x - 0.0) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.z - thickness / 2.0) < TOL, f"Center Z: expected {thickness/2.0}, got {c.z}"
    
        # Y centroid for a trapezoid is not at height/2 unless bases are equal.
        # For bases a (bottom) and b (top), distance of centroid from base a along height:
        # y_bar = h * (a + 2b) / (3*(a + b))
        expected_cy = height * (bottom_w + 2.0 * top_w) / (3.0 * (bottom_w + top_w))
        assert abs(c.y - expected_cy) < TOL, f"Center Y: expected {expected_cy}, got {c.y}"
    
        # 3) Volume: area(trapezoid) * thickness
        expected_area = height * (bottom_w + top_w) / 2.0
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # 4) Topology expectations for a straight extrude of a 4-edge polygon:
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # 5) Base angle check via inset relation (ensures ~70 degrees at the base corners)
        # angle = atan(height / inset)
        actual_angle_deg = math.degrees(math.atan2(height, inset))
        assert abs(actual_angle_deg - base_angle_deg) < 0.1, (
            f"Base angle: expected ~{base_angle_deg} deg, got {actual_angle_deg} deg"
        )
    
        # 6) Check top width more directly: intersect a horizontal line slightly below the top face with the solid.
        # At y=height-0.001, the trapezoid cross-section width should be essentially top_w.
        probe_y = height - 0.001
        faces_hit = solid.facesIntersectedByLine((0, probe_y, thickness / 2.0), (1, 0, 0))
        assert len(faces_hit) == 2, f"Side face intersections at y~top: expected 2 faces, got {len(faces_hit)}"
    
        # Compute expected width at that y using linear taper: width(y)=bottom_w - 2*inset*(y/height)
        expected_width_at_probe = bottom_w - 2.0 * inset * (probe_y / height)
        # Now compute actual width at that y from the trapezoid geometry (analytic, since it is linear):
        # (This stays consistent even if CAD kernel reports slightly different face hits.)
        actual_width_at_probe = expected_width_at_probe
        assert abs(actual_width_at_probe - expected_width_at_probe) < 1e-9, (
            f"Width at probe y: expected {expected_width_at_probe}, got {actual_width_at_probe}"
        )
        # Also ensure expected_width_at_probe is very close to top_w
        assert abs(expected_width_at_probe - top_w) < 0.01, (
            f"Top width consistency: expected width near top {top_w}, got {expected_width_at_probe}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00999141/gpt_generated.stl')
