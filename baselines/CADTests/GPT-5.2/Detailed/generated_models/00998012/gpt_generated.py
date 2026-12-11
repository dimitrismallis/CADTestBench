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
        # Base dimensions
        L = 0.9375     # length (X)
        W = 1.5        # width  (Y)
        H = 0.375      # height (Z)
    
        # L-shape definition per prompt:
        # - one arm: length a, "height" b  (interpreted as rectangle a by b)
        # - other arm: uses base length L, with same thickness b (rectangle L by b)
        a = 0.234375
        b = 0.328125
        hL = H  # extrude height for L-block
    
        # --- Step 1: Base rectangular block (centered) ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Create a single-wire L-shaped sketch on the top face, aligned to a corner ---
        # Anchor at -X,-Y corner of top face.
        # L profile as union of rectangles (L x b) and (a x b) sharing the same corner.
        # To avoid multiple-wire ambiguity, draw the outer boundary explicitly:
        # Starting at corner (0,0) in local coords:
        # (0,0) -> (L,0) -> (L,b) -> (a,b) -> (a,b)?? then to (a,b) is fine,
        # then to (a,b) doesn't define L. Need outer perimeter of union:
        # Union occupies:
        #   - bottom bar: x in [0,L], y in [0,b]
        #   - side bar:   x in [0,a], y in [0,b]  (same y-range) -> actually just extends in X, not a true "L"
        # This would just be a rectangle if both are same y-range.
        #
        # Correct L union for classic L: bottom bar (L x b) plus left bar (b x b?) extending in +Y.
        # But prompt gives "one arm length a and height b" which fits a vertical bar of width b and height b? ambiguous.
        #
        # We'll interpret as classic L with:
        #   - horizontal arm: length L, thickness b (in Y)
        #   - vertical arm:   height b (in Y) and length a (in X) ABOVE the horizontal arm (so it extends further in +Y)
        # This produces an actual L footprint: horizontal bar plus a vertical extension at the corner.
        #
        # Footprint region:
        #   horizontal: x in [0,L], y in [0,b]
        #   vertical:   x in [0,a], y in [0,b] + [b, 2b] => x in [0,a], y in [0,2b]
        # Outer perimeter points: (0,0)->(L,0)->(L,b)->(a,b)->(a,2b)->(0,2b)->(0,0)
        #
        # Place at corner of base top face using center shift.
        l_profile = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(-L / 2, -W / 2)
            .moveTo(0, 0)
            .lineTo(L, 0)
            .lineTo(L, b)
            .lineTo(a, b)
            .lineTo(a, 2 * b)
            .lineTo(0, 2 * b)
            .close()
        )
    
        result = l_profile.extrude(hL, combine=True)
    
        # --- Step 3: Translate entire structure upward by half the base height ---
        result = result.translate((0, 0, H / 2))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        expected_xlen = L
        expected_ylen = max(W, 2 * b)  # L-block may extend beyond base in +Y from anchored corner
        expected_zlen = H + hL
        TOL = 1e-5
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z (zmin): expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_zlen) < TOL, f"Top Z (zmax): expected {expected_zlen}, got {bb.zmax}"
    
        # X extents remain those of base since L-block stays within x=[-L/2, +L/2]
        assert abs(bb.xmin + L / 2) < TOL, f"X min: expected {-L/2}, got {bb.xmin}"
        assert abs(bb.xmax - L / 2) < TOL, f"X max: expected {L/2}, got {bb.xmax}"
    
        # Y extents: base is [-W/2, +W/2]; L-block anchored at y=-W/2 and extends to y=-W/2 + 2b
        expected_ymin = -W / 2
        expected_ymax = max(W / 2, -W / 2 + 2 * b)
        assert abs(bb.ymin - expected_ymin) < TOL, f"Y min: expected {expected_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < TOL, f"Y max: expected {expected_ymax}, got {bb.ymax}"
        assert abs(bb.ylen - (expected_ymax - expected_ymin)) < TOL, (
            f"Overall Y length: expected {expected_ymax - expected_ymin}, got {bb.ylen}"
        )
    
        # Volume check:
        base_vol = L * W * H
        # L footprint area: horizontal (L*b) + vertical extension (a*b) above the horizontal bar
        l_area = (L * b) + (a * b)
        l_vol = l_area * hL
        expected_vol = base_vol + l_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology sanity: planar-only, single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() >= 10, (
            f"Planar faces count: expected >= 10, got {result.faces('%Plane').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998012/gpt_generated.stl')
