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
        h1 = 30.0
        d1 = 30.0
    
        h2 = h1
        d2 = 20.0  # smaller than d1
    
        h3 = 15.0  # shorter than h1/h2
        d3 = 40.0  # larger than d1/d2
    
        hole_d = 6.0  # small circular cut-out
    
        r1, r2, r3 = d1 / 2.0, d2 / 2.0, d3 / 2.0
    
        # --- Step 1: First cylinder, base on XY at Z=0, extends to +Z ---
        cyl1 = cq.Workplane("XY").circle(r1).extrude(h1, combine=False)
    
        # --- Step 2: Second cylinder, same height but smaller diameter, attached to cyl1 base, extends to -Z ---
        cyl2 = cq.Workplane("XY").circle(r2).extrude(-h2, combine=False)
    
        # --- Step 3: Third cylinder, shorter height but larger diameter, attached to other base of cyl2 (at Z=-h2), extends +Z ---
        cyl3 = (
            cq.Workplane("XY", origin=(0, 0, -h2))
            .circle(r3)
            .extrude(h3, combine=False)
        )
    
        # Union into a single solid
        result = cq.Workplane("XY").add(cyl1).union(cyl2).union(cyl3)
    
        # --- Step 4: Small circular cut-out along the full length of all three cylinders (coaxial) ---
        total_zmin = -h2
        total_zmax = h1
        total_len = total_zmax - total_zmin  # h1 + h2
    
        # Cutting cylinder spanning beyond both ends to guarantee thru cut
        cut_cyl = (
            cq.Workplane("XY", origin=(0, 0, total_zmin - 1.0))
            .circle(hole_d / 2.0)
            .extrude(total_len + 2.0, combine=False)
        )
        result = result.cut(cut_cyl)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        assert abs(bb.zmin - (-h2)) < TOL, f"Z min: expected {-h2}, got {bb.zmin}"
        assert abs(bb.zmax - (h1)) < TOL, f"Z max: expected {h1}, got {bb.zmax}"
        assert abs(bb.zlen - (h1 + h2)) < TOL, f"Overall Z length: expected {h1 + h2}, got {bb.zlen}"
    
        # X/Y extents governed by largest diameter (d3)
        assert abs(bb.xlen - d3) < TOL, f"Overall X: expected {d3}, got {bb.xlen}"
        assert abs(bb.ylen - d3) < TOL, f"Overall Y: expected {d3}, got {bb.ylen}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Coaxial symmetry: center of bounding box should be at (0,0, zmid)
        zmid = (bb.zmin + bb.zmax) / 2.0
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"BB center X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"BB center Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - zmid) < TOL, f"BB center Z: expected {zmid}, got {cbb.z}"
    
        # Deterministic cylindrical face count:
        # Outer cylinders: 3 cylindrical faces (one per diameter segment)
        # Inner through-hole: 1 cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical face count: expected 4 (3 outers + 1 hole), got {cyl_faces}"
    
        # Volume check: union volume (with overlap) minus through-hole volume across total height (h1+h2)
        V1 = math.pi * (r1**2) * h1
        V2 = math.pi * (r2**2) * h2
        V3 = math.pi * (r3**2) * h3
        V_overlap_23 = math.pi * (r2**2) * h3  # intersection = smaller radius over overlap height
        V_union = V1 + V2 + V3 - V_overlap_23
    
        V_hole = math.pi * (hole_d / 2.0) ** 2 * (h1 + h2)
        V_expected = V_union - V_hole
        V_actual = solid.Volume()
        assert abs(V_actual - V_expected) / V_expected < 0.01, (
            f"Volume: expected {V_expected:.3f}, got {V_actual:.3f}"
        )
    
        # Hole presence: points along axis at several Z must be void (not inside solid)
        for z in [bb.zmin + 1.0, -h2 * 0.5, 0.0, h1 * 0.5, bb.zmax - 1.0]:
            assert not solid.isInside((0, 0, z)), f"Hole check: expected axis point (0,0,{z}) to be empty"
    
        # Material presence: points away from axis but inside the respective outer radii must be solid
        # (pick points that are definitely outside the hole radius)
        eps = 0.2
        r_outside_hole_1 = (hole_d / 2.0) + 1.0
        assert r_outside_hole_1 < r1 - eps, "Test setup: expected room between hole and cyl1 wall"
        assert solid.isInside((r_outside_hole_1, 0, h1 * 0.5)), "Material check: expected solid in cyl1 region"
    
        r_outside_hole_2 = (hole_d / 2.0) + 1.0
        assert r_outside_hole_2 < r2 - eps, "Test setup: expected room between hole and cyl2 wall"
        assert solid.isInside((r_outside_hole_2, 0, -h2 * 0.5)), "Material check: expected solid in cyl2 region"
    
        r_outside_hole_3 = (hole_d / 2.0) + 1.0
        assert r_outside_hole_3 < r3 - eps, "Test setup: expected room between hole and cyl3 wall"
        assert solid.isInside((r_outside_hole_3, 0, -h2 + h3 * 0.5)), "Material check: expected solid in cyl3 region"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00003763/gpt_generated.stl')
