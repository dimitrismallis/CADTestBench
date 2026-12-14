import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given in prompt) ---
        L = 0.21429      # length (X)
        W = 0.75         # width  (Y)
        H = 0.21429      # height (Z)
    
        hole_d = 0.05371
        hole_r = hole_d / 2.0
        pad = 0.048699   # padding from each end edge to hole center along X
    
        # Derived: hole centers from origin (part is centered)
        x_off = (L / 2.0) - pad
        hole_pts = [(-x_off, 0.0), (x_off, 0.0)]
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Two through-holes from top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)  # through-hole
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces for the 2 holes
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two holes), got {cyl_faces}"
    
        # Top face should have exactly 2 circular edges (hole rims)
        top_circles = result.faces(">Z").edges("%Circle").size()
        assert top_circles == 2, f"Top-face circular edges: expected 2 (two hole rims), got {top_circles}"
    
        # Hole placement / padding verification via containment sampling.
        # Coordinate expectations:
        # - End edges at x=±L/2
        # - Hole centers at x=±(L/2 - pad)
        # Check that points on hole axes at mid-height are void (not inside solid)
        # and points just outside the hole radius are solid.
        z_mid = 0.0
        eps = 1e-3  # small sampling delta
    
        for sx in (-1.0, 1.0):
            x = sx * x_off
    
            # On the hole axis: should be void
            assert not solid.isInside((x, 0.0, z_mid), tolerance=1e-6), (
                f"Hole axis void check at x={x}: expected point to be in void, but isInside returned True"
            )
    
            # Slightly outside hole radius in Y: should be solid material
            y_outside = (hole_r + 5 * eps)
            assert solid.isInside((x, y_outside, z_mid), tolerance=1e-6), (
                f"Hole outside check at x={x}, y={y_outside}: expected point to be in solid, but isInside returned False"
            )
    
            # Check padding meaning: at the end edge centerline (just inside the body),
            # point should be solid (since hole center is pad away, not at the edge).
            x_near_end_inside = sx * (L / 2.0 - eps)
            assert solid.isInside((x_near_end_inside, 0.0, z_mid), tolerance=1e-6), (
                f"End-region solid check near x={x_near_end_inside}: expected solid near end edge, got void"
            )
    
        # Center should be solid (no central hole)
        assert solid.isInside((0.0, 0.0, 0.0), tolerance=1e-6), (
            "Center point containment: expected center (0,0,0) to be inside solid material"
        )
    
        # Volume check: box minus two cylindrical holes
        box_vol = L * W * H
        holes_vol = 2.0 * math.pi * (hole_r ** 2) * H
        expected_vol = box_vol - holes_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol} (box minus 2 holes), got {actual_vol}, rel_err={rel_err}"
        )
    
        # Symmetry: bounding-box center at origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"Center of bound box: expected near (0,0,0), got ({cbb.x},{cbb.y},{cbb.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00033624/gpt_generated.stl')
