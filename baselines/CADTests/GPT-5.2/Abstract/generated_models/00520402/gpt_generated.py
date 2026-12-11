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
        outer_r = 15.0
        wall = 2.0
        inner_r = outer_r - wall
        height = 120.0
    
        # Semi-circular cut parameters
        cut_r = outer_r + 5.0
        cut_len = 40.0
        z0 = height / 2.0
    
        # --- Step 1: Create outer cylinder (standing on XY plane, extruded along +Z) ---
        outer = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Hollow it out ---
        tube = outer.faces(">Z").workplane().circle(inner_r).cutThruAll()
    
        # --- Step 3: Cut off a semi-circular shape in the middle ---
        # Build a semicircle profile that bulges into -Y, so subtracting it removes the +Y half of the tube
        # (because the cutter occupies y<=0, leaving y>=0 uncut). We want +Y to be void, so instead we
        # make cutter bulge into +Y and then mirror? Simpler: make cutter bulge into +Y, then rotate 180 about X
        # is messy. Better: keep a +Y bulge but translate it to cover +Y region with a D-shape that lives in +Y:
        # We'll explicitly construct the D-shape occupying y>=0 and cut it, ensuring +Y is removed.
        semi_profile = (
            cq.Workplane("XY")
            .moveTo(-cut_r, 0.0)
            .threePointArc((0.0, cut_r), (cut_r, 0.0))  # bulge into +Y => profile is y>=0
            .lineTo(-cut_r, 0.0)
            .close()
        )
    
        semi_cutter = semi_profile.workplane(offset=z0 - cut_len / 2.0).extrude(cut_len)
    
        result = tube.cut(semi_cutter)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - 2 * outer_r) < TOL, f"X len: expected {2*outer_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_r) < TOL, f"Y len: expected {2*outer_r}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z len: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        base_vol = math.pi * (outer_r**2 - inner_r**2) * height
        cut_vol = 0.5 * math.pi * (outer_r**2 - inner_r**2) * cut_len
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 5, f"Planar faces: expected >=5, got {plane_faces}"
    
        circ_edges = result.edges("%Circle").size()
        assert circ_edges >= 4, f"Circular edges: expected >=4, got {circ_edges}"
    
        # Verify cut side: +Y should be void in the middle, -Y should remain
        test_r = (inner_r + outer_r) / 2.0
        p_keep = (0.0, -test_r, z0)
        p_cut = (0.0, +test_r, z0)
        assert solid.isInside(p_keep, tolerance=1e-6) is True, f"Containment: expected material at {p_keep}"
        assert solid.isInside(p_cut, tolerance=1e-6) is False, f"Containment: expected void at {p_cut}"
    
        # Outside cut region, both sides should still have material
        z_out = 10.0
        p_pos_out = (0.0, +test_r, z_out)
        p_neg_out = (0.0, -test_r, z_out)
        assert solid.isInside(p_pos_out, tolerance=1e-6) is True, f"Containment: expected material at {p_pos_out}"
        assert solid.isInside(p_neg_out, tolerance=1e-6) is True, f"Containment: expected material at {p_neg_out}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520402/gpt_generated.stl')
