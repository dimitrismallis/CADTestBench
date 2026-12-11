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
        L = 120.0  # length (X)
        W = 30.0   # width  (Y)
        H = 20.0   # height (Z)
        r = 8.0    # radius of semi-cylindrical groove
    
        # --- Step 1: Create the long rectangular prism ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut a semi-circle shape along the length ---
        # Circle on YZ, extrude along X (normal of YZ plane), then lift to z=H/2 for a semi-cylinder cut.
        cutter = (
            cq.Workplane("YZ")
            .circle(r)
            .extrude(L, both=True)          # along X, length L, centered at x=0
            .translate((0, 0, H / 2.0))     # centerline at top plane z=+H/2
        )
        result = base.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Volume check: box minus half-cylinder volume (semi-cylinder runs length L)
        box_vol = L * W * H
        semi_cyl_vol = 0.5 * math.pi * (r ** 2) * L
        expected_vol = box_vol - semi_cyl_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Cylindrical face(s) from groove: OCCT may split the cylindrical surface into multiple faces.
        cyl_wp = result.faces("%CYLINDER")
        cyl_count = cyl_wp.size()
        assert cyl_count >= 1, f"Cylindrical faces: expected >=1 (groove), got {cyl_count}"
    
        # Cylindrical faces should span (approximately) the full length in X
        cyl_shapes = cyl_wp.vals()
        # union bounding box across the cylindrical faces
        xmin = min(f.BoundingBox().xmin for f in cyl_shapes)
        xmax = max(f.BoundingBox().xmax for f in cyl_shapes)
        xspan = xmax - xmin
        assert abs(xspan - L) < 0.2, f"Cylindrical groove X span: expected ~{L}, got {xspan}"
    
        # Cylindrical faces should be near the top: z should range from (H/2 - r) to (H/2) approximately
        zmin = min(f.BoundingBox().zmin for f in cyl_shapes)
        zmax = max(f.BoundingBox().zmax for f in cyl_shapes)
        assert abs(zmax - (H / 2.0)) < 0.2, f"Cylindrical groove zmax: expected ~{H/2.0}, got {zmax}"
        assert abs(zmin - (H / 2.0 - r)) < 0.2, f"Cylindrical groove zmin: expected ~{H/2.0 - r}, got {zmin}"
    
        # Containment tests:
        void_pt = (0, 0, H / 2.0 - r * 0.5)  # inside the removed half-cylinder region
        assert not solid.isInside(void_pt, tolerance=1e-6), (
            f"Containment: expected point {void_pt} in groove void to be outside solid, but it is inside"
        )
        mat_pt = (0, 0, -H / 2.0 + 1.0)      # clearly inside remaining material
        assert solid.isInside(mat_pt, tolerance=1e-6), (
            f"Containment: expected point {mat_pt} near bottom core to be inside solid, but it is outside"
        )
    
        # Planar top and bottom faces should exist
        top_planes = result.faces(">Z").faces("%PLANE").size()
        bot_planes = result.faces("<Z").faces("%PLANE").size()
        assert top_planes == 1, f"Top planar face count: expected 1, got {top_planes}"
        assert bot_planes == 1, f"Bottom planar face count: expected 1, got {bot_planes}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00006892/gpt_generated.stl')
