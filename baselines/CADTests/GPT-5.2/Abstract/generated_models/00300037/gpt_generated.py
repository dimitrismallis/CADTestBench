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
        # U outer size
        W = 80.0   # overall X width
        D = 60.0   # overall Y depth
        H = 20.0   # extrusion height (Z)
    
        # Wall thickness of U (sides and bottom)
        t = 10.0
    
        # Pads (squares) on bottom left and bottom right
        pad_s = 16.0       # square side
        overlap = 2.0      # how much it overlaps into the outer rectangle area
    
        # Derived inner rectangle for U cutout
        inner_w = W - 2 * t
        inner_d = D - t  # open at top: keep bottom thickness t, remove above it
        assert inner_w > 0 and inner_d > 0
    
        # --- Step 1: Create U-shaped sketch as outer rectangle minus inner rectangle (open at +Y) ---
        # Outer centered at origin, spans x=[-W/2, W/2], y=[-D/2, D/2]
        # Inner cutout shifted upward so it leaves bottom thickness t and opens through top.
        # Inner spans x=[-inner_w/2, inner_w/2], y from (-D/2 + t) to (+D/2) => centered at y = t/2
        u_solid = (
            cq.Workplane("XY")
            .rect(W, D)
            .rect(inner_w, inner_d)
            .extrude(H, combine=False)
        )
        # Note: In CadQuery, multiple pending wires extrude as multiple solids;
        # we need outer extrude then cut inner. Do it explicitly:
        outer = cq.Workplane("XY").rect(W, D).extrude(H)
        inner = cq.Workplane("XY").center(0, t/2).rect(inner_w, inner_d).extrude(H)
        u_solid = outer.cut(inner)
    
        # --- Step 2: Create two square pads at bottom-left and bottom-right corners, with slight overlap ---
        # Bottom edge is at y = -D/2. Left outer edge is at x = -W/2, right at x = +W/2.
        # Place pads so that they protrude outward by (pad_s - overlap) in X,
        # and protrude downward by (pad_s - overlap) in Y, while overlapping 'overlap' into the U.
        left_center = (
            -W / 2 - pad_s / 2 + overlap,
            -D / 2 - pad_s / 2 + overlap
        )
        right_center = (
            +W / 2 + pad_s / 2 - overlap,
            -D / 2 - pad_s / 2 + overlap
        )
    
        pads = (
            cq.Workplane("XY")
            .pushPoints([left_center, right_center])
            .rect(pad_s, pad_s)
            .extrude(H)
        )
    
        # --- Step 3: Union pads to U body ---
        result = u_solid.union(pads)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected bounding box:
        # X extends by pad protrusion: W/2 + (pad_s - overlap)
        expected_xlen = W + 2 * (pad_s - overlap)
        # Y extends downward by pad protrusion: D/2 + (pad_s - overlap) on min side only
        expected_ylen = D + (pad_s - overlap)
        expected_zlen = H
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Ensure single solid (pads unioned with body)
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check: U volume + two pad volumes - overlap with outer rectangle area (already part of U)
        # U cross-section area = outer area - inner cutout area
        outer_area = W * D
        inner_area = inner_w * inner_d
        u_area = outer_area - inner_area
        u_vol = u_area * H
    
        # Each pad adds only the portion outside the original outer rectangle:
        # In X, outside width = (pad_s - overlap); in Y, outside depth = (pad_s - overlap)
        # So added area per pad = pad_s^2 - overlap^2? Let's compute exactly:
        # Pad overlaps inside original outer rectangle by overlap in X and overlap in Y, so intersection area = overlap * overlap.
        # Since pad is positioned to overlap exactly overlap in both x and y directions.
        added_area_per_pad = pad_s * pad_s - overlap * overlap
        expected_vol = u_vol + 2 * added_area_per_pad * H
    
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Verify U opening exists: point in the void region should be outside the solid.
        # Choose a point well inside inner void: x=0, y=+D/2 - 1, z=H/2
        void_point = (0, D/2 - 1.0, H/2)
        assert not solid.isInside(void_point, tolerance=1e-6), f"Void check: expected point {void_point} to be outside solid"
    
        # Verify bottom bar exists: point inside bottom thickness region should be inside.
        solid_point = (0, -D/2 + t/2, H/2)
        assert solid.isInside(solid_point, tolerance=1e-6), f"Bottom bar check: expected point {solid_point} inside solid"
    
        # Verify pad protrusions exist (material outside original outer rectangle)
        # Left protrusion point: slightly outside original outer rectangle on (-X, -Y)
        left_protrusion_point = (-W/2 - (pad_s - overlap)/2, -D/2 - (pad_s - overlap)/2, H/2)
        right_protrusion_point = ( W/2 + (pad_s - overlap)/2, -D/2 - (pad_s - overlap)/2, H/2)
        assert solid.isInside(left_protrusion_point, tolerance=1e-6), (
            f"Left pad protrusion: expected point {left_protrusion_point} inside solid"
        )
        assert solid.isInside(right_protrusion_point, tolerance=1e-6), (
            f"Right pad protrusion: expected point {right_protrusion_point} inside solid"
        )
    
        # Planar faces should exist (top and bottom at least)
        assert result.faces("%Plane").size() >= 2, (
            f"Planar faces count: expected >= 2, got {result.faces('%Plane').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00300037/gpt_generated.stl')
