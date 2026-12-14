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
        # Regular hexagon side lengths
        s1 = 1.15342
        s2 = 0.865066
        s3 = 0.576711
    
        # Extrusion heights
        h1 = 0.249723
        h2 = 0.199778
        h3 = 0.099889
        h4 = 0.079911
    
        # "Effective radius" for equilateral triangle: use as circumradius R
        # For an equilateral triangle, side a = sqrt(3) * R
        tri_R = 0.228054
        tri_side = math.sqrt(3.0) * tri_R
    
        # Rotations (degrees) to avoid vertex alignment between tiers
        rot1 = 0.0
        rot2 = 7.0
        rot3 = 19.0
        rot4 = 33.0
    
        # Helper: polygon() expects diameter across vertices (circumscribed circle diameter)
        # For a regular hexagon, circumradius R = side length s, so diameter D = 2*s
        def hex_diam_from_side(s: float) -> float:
            return 2.0 * s
    
        # --- Step 1: Base hexagon prism ---
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_diam_from_side(s1))
            .rotate((0, 0, 0), (0, 0, 1), rot1)
            .extrude(h1)
        )
    
        # --- Step 2: Second smaller hexagon on top (rotated) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(6, hex_diam_from_side(s2))
            .rotate((0, 0, 0), (0, 0, 1), rot2)
            .extrude(h2)
        )
    
        # --- Step 3: Third smaller hexagon on top (rotated differently) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(6, hex_diam_from_side(s3))
            .rotate((0, 0, 0), (0, 0, 1), rot3)
            .extrude(h3)
        )
    
        # --- Step 4: Triangle on top (rotated differently) ---
        # Use polygon(3, diameter) where diameter is across vertices = 2*circumradius
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(3, 2.0 * tri_R)
            .rotate((0, 0, 0), (0, 0, 1), rot4)
            .extrude(h4)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall height
        expected_z = h1 + h2 + h3 + h4
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # XY extents: bounded by circumdiameter of largest hex; also not smaller than across-flats.
        circum_d1 = 2.0 * s1
        across_flats1 = math.sqrt(3.0) * s1
        assert bb.xlen <= circum_d1 * 1.0005 + TOL, f"BB X upper bound: expected <= {circum_d1}, got {bb.xlen}"
        assert bb.ylen <= circum_d1 * 1.0005 + TOL, f"BB Y upper bound: expected <= {circum_d1}, got {bb.ylen}"
        assert bb.xlen >= across_flats1 * 0.999 - TOL, f"BB X lower bound: expected >= {across_flats1}, got {bb.xlen}"
        assert bb.ylen >= across_flats1 * 0.999 - TOL, f"BB Y lower bound: expected >= {across_flats1}, got {bb.ylen}"
    
        # Centering in X,Y should be at origin
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY: expected (0,0), got ({c.x},{c.y})"
    
        # Face types: prisms only => planar faces only
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar, planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
    
        # There should be 1 solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Top face should be triangular (3 outer edges)
        top_face = result.faces(">Z").val()
        top_edges = cq.Workplane(obj=top_face).edges().size()
        assert top_edges == 3, f"Top face edge count: expected 3 (triangle), got {top_edges}"
    
        # Volume check: sum of (area * height) for each tier
        def hex_area(s: float) -> float:
            return (3.0 * math.sqrt(3.0) / 2.0) * (s ** 2)
    
        tri_area = (math.sqrt(3.0) / 4.0) * (tri_side ** 2)
    
        v1 = hex_area(s1) * h1
        v2 = hex_area(s2) * h2
        v3 = hex_area(s3) * h3
        v4 = tri_area * h4
        expected_vol = v1 + v2 + v3 + v4
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 2e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Center-of-mass Z check: weighted average of each tier centroid
        z1 = (0.0 + h1 / 2.0)
        z2 = (h1 + h2 / 2.0)
        z3 = (h1 + h2 + h3 / 2.0)
        z4 = (h1 + h2 + h3 + h4 / 2.0)
        expected_cz = (v1 * z1 + v2 * z2 + v3 * z3 + v4 * z4) / expected_vol
        assert abs(c.z - expected_cz) < 5e-3, f"Center Z: expected ~{expected_cz}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00853706/gpt_generated.stl')
