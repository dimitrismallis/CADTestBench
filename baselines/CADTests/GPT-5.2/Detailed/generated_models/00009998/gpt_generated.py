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
        # --- Parameters (units as given by prompt) ---
        L = 0.333333   # rectangle length (X)
        W = 0.066667   # rectangle width  (Y)
        H = 0.083333   # rectangle height (Z)
    
        r = 0.022222   # cylinder radius
        cyl_h = 0.666667
    
        # Place cylinder very close to one X-edge on the top face.
        # Keep it fully on the top face (center at least r from edge).
        clearance = 0.0005
        x_c = L/2 - r - clearance
        y_c = 0.0
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cylinder on top, near one side edge, protruding upward ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_c, y_c)
            .circle(r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: X and Y should remain base dimensions (cylinder stays within footprint)
        assert abs(bb.xlen - L) < 5*TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 5*TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < 5*TOL, f"Overall Z height: expected {H + cyl_h}, got {bb.zlen}"
    
        # Z min/max positions (centered base means bottom at -H/2, top of cylinder at H/2 + cyl_h)
        assert abs(bb.zmin - (-H/2)) < 5*TOL, f"Zmin: expected {-H/2}, got {bb.zmin}"
        assert abs(bb.zmax - (H/2 + cyl_h)) < 5*TOL, f"Zmax: expected {H/2 + cyl_h}, got {bb.zmax}"
    
        # Volume check (box + cylinder; no overlap volume since cylinder starts at top face)
        expected_vol = (L * W * H) + (math.pi * r * r * cyl_h)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 2e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face type expectations:
        # Box has 6 planar faces; adding cylinder adds: 1 cylindrical lateral face + 1 planar top face of cylinder.
        # The original top face of box becomes split into planar regions but still planar.
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (cylinder side), got {cyl_faces}"
    
        # There should be at least 7 planar faces after union (typically 8 due to split top face)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 7, f"Planar faces: expected >= 7, got {planar_faces}"
    
        # Containment checks:
        # Point inside cylinder, above plate, near cylinder axis should be inside.
        inside_pt = (x_c, y_c, H/2 + cyl_h/2)
        assert solid.isInside(inside_pt, tolerance=1e-6), f"Containment: expected point {inside_pt} inside solid"
    
        # Point above plate but far from cylinder should be outside.
        outside_pt = (-L/2 + 0.01, 0.0, H/2 + 0.01)
        assert not solid.isInside(outside_pt, tolerance=1e-6), f"Containment: expected point {outside_pt} outside solid"
    
        # Cylinder should be near +X edge: cylinder axis x coordinate close to +L/2
        assert (L/2 - x_c - r) < 0.002, f"Cylinder proximity to +X edge: expected <0.002, got {L/2 - x_c - r}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009998/gpt_generated.stl')
