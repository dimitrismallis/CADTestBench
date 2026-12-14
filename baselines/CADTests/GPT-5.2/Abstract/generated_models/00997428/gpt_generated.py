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
        outer_d = 60.0
        outer_r = outer_d / 2.0
        height = 80.0
    
        wall = 4.0
        inner_r = outer_r - wall
    
        # inner cavity depth smaller than full height -> leaves bottom thickness
        cavity_depth = 65.0  # < height
        bottom_thickness = height - cavity_depth  # expected remaining material at bottom
    
        rod_r = 3.0
        rod_len = outer_d + 6.0  # slightly larger than bucket diameter
        rod_z = height - 10.0    # towards top
    
        # --- Step 1: Outer cylinder (bucket exterior) ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Inner cavity cut from the top, not through the bottom ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .cutBlind(-cavity_depth)  # cut downwards from top
        )
    
        # --- Step 3: Horizontal rod near the top that passes through both sides ---
        # Build rod along +X from YZ plane, then shift -rod_len/2 to center about X=0
        rod = (
            cq.Workplane("YZ")
            .circle(rod_r)
            .extrude(rod_len)                  # along +X
            .translate((-rod_len / 2.0, 0, rod_z))
        )
        result = result.union(rod)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: X extended by rod length, Y matches outer diameter, Z matches height (rod is within Z span)
        assert abs(bb.xlen - rod_len) < TOL, f"BB X length: expected {rod_len}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"BB Y length: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"BB Z length: expected {height}, got {bb.zlen}"
    
        # Model should be centered in X and Y; Z center should be at mid-height
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBB X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBB Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - height / 2.0) < TOL, f"CenterOfBB Z: expected {height/2.0}, got {cbb.z}"
    
        # Ensure it's one solid (rod unioned)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cavity does not go through: bottom center should be inside, cavity region should be outside
        assert bottom_thickness > 0, f"Bottom thickness must be > 0, got {bottom_thickness}"
        assert solid.isInside((0, 0, bottom_thickness / 2.0), tolerance=1e-6), (
            "Bottom material check: expected point inside solid at bottom center, but it was outside"
        )
        assert not solid.isInside((0, 0, height - cavity_depth / 2.0), tolerance=1e-6), (
            "Cavity check: expected point inside cavity to be outside solid, but it was inside"
        )
    
        # Rod should protrude slightly beyond bucket diameter in X
        assert bb.xmax > outer_r + 1.0, f"Rod protrusion +X: expected > {outer_r+1.0}, got {bb.xmax}"
        assert bb.xmin < -outer_r - 1.0, f"Rod protrusion -X: expected < {-outer_r-1.0}, got {bb.xmin}"
    
        # Volume check: outer cylinder - inner cavity + rod (minus overlap with bucket walls)
        outer_vol = math.pi * outer_r**2 * height
        cavity_vol = math.pi * inner_r**2 * cavity_depth
        rod_vol = math.pi * rod_r**2 * rod_len
        naive_expected = outer_vol - cavity_vol + rod_vol
    
        actual_vol = solid.Volume()
        assert actual_vol < naive_expected, (
            f"Volume: expected actual < naive_expected due to overlap; naive {naive_expected:.1f}, actual {actual_vol:.1f}"
        )
        # Rough lower bound by subtracting a small overlap estimate (rod through two walls region)
        lower_bound = naive_expected - (math.pi * rod_r**2 * (2 * wall + 2.0))
        assert actual_vol > lower_bound, (
            f"Volume: expected > {lower_bound:.1f} (rough lower bound), got {actual_vol:.1f}"
        )
    
        # Face type sanity: should include cylindrical faces (outer, inner, rod)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected >= 3 (outer+inner+rod), got {cyl_faces}"
    
        # Planar faces: at least bottom outer, top annulus, cavity bottom, and rod endcaps => >= 5
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces >= 5, f"Planar faces: expected >= 5, got {plane_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997428/gpt_generated.stl')
