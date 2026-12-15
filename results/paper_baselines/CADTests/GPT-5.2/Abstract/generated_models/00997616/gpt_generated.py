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
        rect_w = 80.0   # longer edge along X
        rect_h = 40.0
        tri_h = 25.0    # height of isosceles triangle above rectangle
        notch = 10.0    # size of corner cutouts (right triangles)
        thickness = 3.0 # extrusion thickness (small amount)
    
        # --- Step 1: Sketch rectangle on XY ---
        wp = cq.Workplane("XY")
    
        # We'll construct the full outer "house" outline explicitly to avoid
        # ambiguity about unioning triangle and rectangle.
        # Rectangle spans x=[-rect_w/2, +rect_w/2], y=[-rect_h/2, +rect_h/2]
        xL, xR = -rect_w/2.0, rect_w/2.0
        yB, yT = -rect_h/2.0, rect_h/2.0
    
        # Triangle base is the top edge of rectangle (from xL..xR at yT),
        # apex centered at x=0, y=yT+tri_h.
        apex = (0.0, yT + tri_h)
    
        # --- Step 2: Cut bottom two corners as small right triangles ---
        # Bottom edge is y=yB. Remove triangles at (xL,yB) and (xR,yB)
        # by "insetting" along bottom and sides:
        # left bottom corner cut results in points:
        # (xL+notch, yB) and (xL, yB+notch)
        # right bottom corner cut results in points:
        # (xR-notch, yB) and (xR, yB+notch)
        p1 = (xL + notch, yB)       # bottom edge after left notch
        p2 = (xR - notch, yB)       # bottom edge before right notch
        p3 = (xR, yB + notch)       # right side after notch
        p4 = (xR, yT)               # top right of rectangle
        p5 = apex                   # roof apex
        p6 = (xL, yT)               # top left of rectangle
        p7 = (xL, yB + notch)       # left side after notch
    
        # --- Step 3: Create the closed wire / face and extrude ---
        result = (
            wp
            .moveTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .lineTo(*p4)
            .lineTo(*p5)
            .lineTo(*p6)
            .lineTo(*p7)
            .close()
            .extrude(thickness)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        exp_x = rect_w
        exp_y = rect_h + tri_h
        exp_z = thickness
        assert abs(bb.xlen - exp_x) < TOL, f"X size: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Y size: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Z size: expected {exp_z}, got {bb.zlen}"
    
        # Expect single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check via 2D area * thickness.
        # Outer house area = rectangle + triangle - 2*notch_triangle
        rect_area = rect_w * rect_h
        tri_area = 0.5 * rect_w * tri_h
        notch_area = 0.5 * notch * notch
        exp_area = rect_area + tri_area - 2.0 * notch_area
        exp_vol = exp_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.01, (
            f"Volume: expected {exp_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face topology: For an extruded planar profile with no holes:
        # 2 planar caps (+Z and -Z) plus one side face per profile edge.
        # Profile edges count = 7 (we built a 7-vertex polygon).
        # So planar faces = 2, total faces = 2 + 7 = 9.
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert planar_faces == 9, f"Planar faces: expected 9 (all planar), got {planar_faces}"
        assert total_faces == 9, f"Total faces: expected 9, got {total_faces}"
    
        # Edges: extruded prism from n-gon has 3n edges (n top, n bottom, n vertical)
        n = 7
        total_edges = result.edges().size()
        assert total_edges == 3 * n, f"Edges: expected {3*n}, got {total_edges}"
    
        # Symmetry about YZ plane (x=0) should hold.
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected 0 (symmetry), got {com.x}"
        assert abs(com.z - thickness/2.0) < 1e-6, f"Center of mass Z: expected {thickness/2.0}, got {com.z}"
    
        # Corner cutouts: points near bottom corners should be outside;
        # points just inside the remaining bottom edge should be inside.
        zmid = thickness / 2.0
        # Outside near removed corner triangles
        assert not solid.isInside((xL + notch*0.2, yB + notch*0.2, zmid), tolerance=1e-6), (
            "Left notch: expected point to be outside solid, but it is inside"
        )
        assert not solid.isInside((xR - notch*0.2, yB + notch*0.2, zmid), tolerance=1e-6), (
            "Right notch: expected point to be outside solid, but it is inside"
        )
        # Inside near center bottom
        assert solid.isInside((0.0, yB + 1.0, zmid), tolerance=1e-6), (
            "Bottom center: expected point to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997616/gpt_generated.stl')
