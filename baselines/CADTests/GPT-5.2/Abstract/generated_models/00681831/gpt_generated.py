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
        R = 20.0          # cylinder radius
        H = 12.0          # extrusion height
    
        # Isosceles trapezium (trapezoid) cutout parameters in XY
        trap_top_w = 10.0     # top edge width
        trap_bot_w = 16.0     # bottom edge width
        trap_h = 6.0          # trapezoid height (in -Y direction from its top edge)
    
        # Place trapezoid at the top of the circle so it bites into the perimeter
        y_top = R - 0.5
        y_bot = y_top - trap_h
    
        x1 = trap_top_w / 2.0
        x2 = trap_bot_w / 2.0
        trapezoid_pts = [
            (-x1, y_top),
            ( x1, y_top),
            ( x2, y_bot),
            (-x2, y_bot),
        ]
    
        # --- Step 1: Create base cylinder by sketching a circle and extruding ---
        base = cq.Workplane("XY").circle(R).extrude(H)
    
        # --- Step 2: Cut a small isosceles trapezium from the top (through all) ---
        result = (
            base
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .polyline(trapezoid_pts).close()
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: cut doesn't change overall extents in X/Y, height stays H
        assert abs(bb.xlen - 2 * R) < TOL, f"BB X length: expected {2*R}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R) < TOL, f"BB Y length: expected {2*R}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"BB Z length: expected {H}, got {bb.zlen}"
    
        # Volume: cylinder minus trapezoid prism (area * height)
        cyl_vol = math.pi * R * R * H
        trap_area = 0.5 * (trap_top_w + trap_bot_w) * trap_h
        expected_vol = cyl_vol - trap_area * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Curved faces: the notch typically splits the outer cylinder into 2 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer wall split by notch), got {cyl_faces}"
    
        # The cut creates 4 vertical planar faces (perpendicular to Z)
        vertical_cut_faces = result.faces("%Plane").faces("#Z").size()
        assert vertical_cut_faces == 4, (
            f"Vertical planar faces from cut: expected 4, got {vertical_cut_faces}"
        )
    
        # There must be planar faces with normals +/-Z (top & bottom, possibly split into multiple)
        topish = result.faces("%Plane").faces("+Z").size()
        bottomish = result.faces("%Plane").faces("-Z").size()
        assert topish >= 1, f"Top planar faces (+Z): expected >=1, got {topish}"
        assert bottomish >= 1, f"Bottom planar faces (-Z): expected >=1, got {bottomish}"
    
        # Notch existence via point-inside tests at mid-height
        p_cut = (0.0, y_top - trap_h / 2.0, H / 2.0)  # inside intended trapezoid region
        assert not solid.isInside(p_cut, tolerance=1e-6), (
            f"Cutout check: point {p_cut} should be outside solid after cut, but isInside returned True"
        )
    
        p_in = (0.0, 0.0, H / 2.0)  # center should remain
        assert solid.isInside(p_in, tolerance=1e-6), (
            f"Containment check: point {p_in} should be inside solid, but isInside returned False"
        )
    
        # Point inside circle but safely below/away from the top cut should still be inside
        p_side = (12.0, 10.0, H / 2.0)
        r2 = p_side[0] ** 2 + p_side[1] ** 2
        assert r2 < (R - 0.1) ** 2, (
            f"Test point p_side should be inside circle; expected r^2<{(R-0.1)**2:.3f}, got r^2={r2:.3f}"
        )
        assert solid.isInside(p_side, tolerance=1e-6), (
            f"Side region check: point {p_side} should be inside solid, but isInside returned False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681831/gpt_generated.stl')
