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
        # --- Parameters (units as given) ---
        L = 1.5
        W = 1.02857
        H = 0.17143
    
        hole_d = 0.095635
        inset_L = 0.263507  # inset along length (X direction)
        inset_W = 0.219429  # inset along width  (Y direction)
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Four through-holes on the top face, inset from edges ---
        hole_rect_x = L - 2 * inset_L
        hole_rect_y = W - 2 * inset_W
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(hole_rect_x, hole_rect_y, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        # Centered about origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Solid center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # One solid only
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Top/bottom planar faces exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Cylindrical faces: 4 holes -> 4 cylindrical faces
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (one per hole), got {cyl_faces}"
    
        # Hole verification on the top face: expect 4 circular edges (hole rims)
        top = result.faces(">Z")
        top_circles = top.edges("%CIRCLE").vals()
        assert len(top_circles) == 4, f"Top face circular edges: expected 4, got {len(top_circles)}"
    
        # Each circular edge center must match expected inset coordinates
        hx = (L / 2) - inset_L
        hy = (W / 2) - inset_W
        expected_xy = [(sx * hx, sy * hy) for sx in (-1, 1) for sy in (-1, 1)]
    
        measured_xy = []
        for e in top_circles:
            ce = e.CenterOfBoundBox()
            measured_xy.append((ce.x, ce.y))
    
            # Circle should be at z ~= +H/2
            assert abs(ce.z - (H / 2)) < 5 * TOL, (
                f"Hole rim Z: expected ~{H/2}, got {ce.z}"
            )
    
        # Match measured centers to expected centers (order-independent)
        def closest_dist(p, candidates):
            return min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in candidates)
    
        for p in measured_xy:
            d = closest_dist(p, expected_xy)
            assert d < 5 * TOL, (
                f"Hole center XY mismatch: expected near one of {expected_xy}, got {p} (min dist {d})"
            )
    
        # Hole diameter check via circle-edge bounding box xlen/ylen ~ diameter
        for e in top_circles:
            ebb = e.BoundingBox()
            # For a circle in XY plane, xlen and ylen should both be close to diameter
            assert abs(ebb.xlen - hole_d) < 5 * TOL, f"Hole diameter (x): expected {hole_d}, got {ebb.xlen}"
            assert abs(ebb.ylen - hole_d) < 5 * TOL, f"Hole diameter (y): expected {hole_d}, got {ebb.ylen}"
    
        # Volume check: base volume minus 4 cylindrical hole volumes
        base_vol = L * W * H
        hole_vol = 4 * (math.pi * (hole_d / 2) ** 2 * H)
        expected_vol = base_vol - hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00006578/gpt_generated.stl')
