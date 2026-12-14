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
        # --- Parameters (mm) ---
        rect_len = 120.0     # long dimension along X
        rect_w   = 30.0      # short dimension along Y (also trapezium base length)
        trap_h   = 25.0      # trapezium height (extends in +X from rectangle short edge)
        trap_top = 16.0      # trapezium top length (must be < rect_w for tapered sides)
        thickness = 12.0     # extrusion thickness along +Z
    
        assert trap_top < rect_w, "trap_top must be smaller than trapezium base (rect_w) for an isosceles trapezium."
    
        # --- Step 1: Create a sketch of a long rectangle (in XY) ---
        # We'll build the final profile as a single closed wire using explicit points.
        # Rectangle spans: x in [-rect_len/2, +rect_len/2], y in [-rect_w/2, +rect_w/2]
        xL = -rect_len / 2.0
        xR =  rect_len / 2.0
        yB = -rect_w / 2.0
        yT =  rect_w / 2.0
    
        # --- Step 2: Create a sketch of an isosceles trapezium attached to the rectangle's +X short edge ---
        # Trapezium base coincides with rectangle's +X edge from yB..yT at x=xR.
        # Trapezium extends to the right (+X) by trap_h.
        # Its top edge is centered on y=0 with length trap_top at x = xR + trap_h.
        xT_top = xR + trap_h
        yTop_hi =  trap_top / 2.0
        yTop_lo = -trap_top / 2.0
    
        # Composite perimeter (counter-clockwise), avoiding repeating the shared base edge:
        # Start at rectangle bottom-left, go around rectangle to the attachment edge,
        # then follow trapezium outer edges, then continue around rectangle.
        pts = [
            (xL, yB),        # rectangle bottom-left
            (xR, yB),        # rectangle bottom-right (start of shared base)
            (xT_top, yTop_lo),  # trapezium top-right-lower
            (xT_top, yTop_hi),  # trapezium top-right-upper
            (xR, yT),        # rectangle top-right (end of shared base)
            (xL, yT),        # rectangle top-left
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # --- Step 3: Extrude the combined 2D profile into a 3D solid ---
        result = profile.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        expected_x = rect_len + trap_h
        expected_y = rect_w
        expected_z = thickness
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Expected positioning: symmetric in Y, and centered in Z about thickness/2 (since extrude goes +Z from XY plane)
        center = solid.Center()
        assert abs(center.y) < TOL, f"Center Y: expected ~0 (symmetry), got {center.y}"
        assert abs(center.z - thickness/2.0) < TOL, f"Center Z: expected {thickness/2.0}, got {center.z}"
    
        # Profile area = rectangle area + trapezium area (base=rect_w, top=trap_top, height=trap_h)
        rect_area = rect_len * rect_w
        trap_area = (rect_w + trap_top) * 0.5 * trap_h
        expected_vol = (rect_area + trap_area) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology checks: one solid, no cylindrical faces, and predictable planar faces.
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # For a prism from a 6-vertex planar polygon:
        # - 2 planar faces (top & bottom)
        # - 6 planar side faces
        # Total planar faces = 8
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 8, f"Planar face count: expected 8 (2 caps + 6 sides), got {plane_faces}"
    
        # Ensure the min/max Z faces are present and planar
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670457/gpt_generated.stl')
