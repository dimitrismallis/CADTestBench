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
        # --- Parameters (units as given; CadQuery uses mm but units are arbitrary) ---
        L = 1.5
        W = 1.2
        H = 0.15
    
        d_big = 0.675
        d_small = 0.1968
        edge_gap = 0.033  # clearance from rectangle edge to small-hole circle edge
    
        r_big = d_big / 2.0
        r_small = d_small / 2.0
    
        # side-hole centers along X such that (outer edge) - (hole edge) = edge_gap
        x_side = (L / 2.0) - edge_gap - r_small
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut the big central through-hole ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(d_big)
    
        # --- Step 3: Cut two small through-holes on left and right ---
        result = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_side, 0.0), (x_side, 0.0)])
            .hole(d_small)
        )
    
        # --- Final object verification ---
        TOL = 1e-3  # keep tight; geometry is simple
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        # Centering: should be centered at origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Solid center: expected ~(0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Expect exactly 1 solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: each thru-hole contributes 1 cylindrical face (no counterbore/csk)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (3 through-holes), got {cyl_faces}"
    
        # Position checks using facesIntersectedByLine along +Z from bottom to top
        # Big hole: line at origin should intersect 2 planar faces (top/bottom of prism) but miss material due to hole:
        # facesIntersectedByLine returns faces of the solid intersected by the line; for a through hole along Z,
        # at hole center it should intersect the cylindrical face plus not the top/bottom faces? In OCCT it
        # intersects the cylindrical face and also top/bottom at the circular boundary only; robust approach:
        # check that a point slightly inside the hole is NOT inside the solid.
        inside_pt = (0.0, 0.0, 0.0)
        assert not solid.isInside(inside_pt, tolerance=1e-6), (
            f"Central hole containment: expected point {inside_pt} to be outside solid (in hole), but isInside=True"
        )
    
        # For side holes: their centers should be outside solid as well
        for sx in (-x_side, x_side):
            pt = (sx, 0.0, 0.0)
            assert not solid.isInside(pt, tolerance=1e-6), (
                f"Side hole containment: expected point {pt} to be outside solid (in hole), but isInside=True"
            )
    
        # But a point near the left edge, away from holes, should be inside
        material_pt = (-(L/2 - 0.01), 0.0, 0.0)
        assert solid.isInside(material_pt, tolerance=1e-6), (
            f"Material containment: expected point {material_pt} to be inside solid, but isInside=False"
        )
    
        # Edge gap check: distance from hole edge to outer edge equals edge_gap
        # Outer edge x = ±L/2, hole edge at x = ±(x_side + r_small)
        computed_gap = (L / 2.0) - (x_side + r_small)
        assert abs(computed_gap - edge_gap) < TOL, (
            f"Small-hole edge gap: expected {edge_gap}, got {computed_gap}"
        )
    
        # Volume check (analytical): base volume - cylinders volume
        base_vol = L * W * H
        holes_vol = math.pi * (r_big**2) * H + 2.0 * math.pi * (r_small**2) * H
        expected_vol = base_vol - holes_vol
        actual_vol = solid.Volume()
        # allow small tolerance for kernel numeric differences
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Top and bottom planar faces should still be 2 (outer faces), despite holes they are single faces with inner wires
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top faces at >Z: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom faces at <Z: expected 1, got {bot_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00034239/gpt_generated.stl')
