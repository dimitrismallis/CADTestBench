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
        # --- Parameters from prompt ---
        rect_len_x = 0.043025   # "length"
        rect_wid_y = 0.985934   # "width"
        extrude_h  = 1.39258
    
        # Corner-cut definitions (interpreting "height of the box" as rectangle width in Y,
        # and "box width" as rectangle length in X, consistent with the given rectangle dims)
        top_edge_len = rect_wid_y - 1.19693
        cut_inset_x = 0.5 * (rect_len_x - 0.563939)
    
        # Geometry sanity (these can be negative given the prompt numbers; we still build what is defined)
        # To ensure a valid polygon, interpret negative values as "extend" rather than "inset" where needed.
        # Specifically, we allow the top cut line to extend below the bottom, and insets to go outward.
        y_top = rect_wid_y / 2.0
        y_bottom = -rect_wid_y / 2.0
        x_left = -rect_len_x / 2.0
        x_right = rect_len_x / 2.0
    
        # Vertical drop from top to where the slanted cut meets the side edge
        # "remaining top edge lengths are equal to height minus 1.19693" -> use as vertical drop
        drop_y = top_edge_len
        y_cut = y_top - drop_y  # could be below bottom if drop_y > rect_wid_y
    
        # Horizontal inset of each cut from side edges
        # "width of each cut from the side edges ..." -> interpret as inset in X
        x_inset = cut_inset_x
        x_top_left = x_left + x_inset
        x_top_right = x_right - x_inset
    
        # --- Step 1: Create the irregular hexagon profile as a closed wire ---
        # Polygon points CCW starting at bottom-left
        pts = [
            (x_left,  y_bottom),    # bottom-left
            (x_right, y_bottom),    # bottom-right
            (x_right, y_cut),       # right side up to cut intersection
            (x_top_right, y_top),   # top-right after cut
            (x_top_left,  y_top),   # top-left after cut
            (x_left,  y_cut),       # left side up to cut intersection
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # --- Step 2: Extrude to form the 3D tile ---
        result = profile.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected bounding box:
        # X spans min/max of x_left/x_right and the (possibly outward) cut points.
        exp_xmin = min([p[0] for p in pts])
        exp_xmax = max([p[0] for p in pts])
        exp_ymin = min([p[1] for p in pts])
        exp_ymax = max([p[1] for p in pts])
    
        assert abs(bb.xmin - exp_xmin) < 1e-5, f"BB xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < 1e-5, f"BB xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < 1e-5, f"BB ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < 1e-5, f"BB ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < 1e-5, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < 1e-5, f"BB zmax: expected {extrude_h}, got {bb.zmax}"
        assert abs(bb.zlen - extrude_h) < 1e-5, f"BB zlen: expected {extrude_h}, got {bb.zlen}"
    
        # Face counts: an extruded N-gon has N+2 planar faces (N side faces + top + bottom)
        # Here N=6 (hexagon) => 8 faces, all planar.
        n_faces = result.faces().size()
        n_planar = result.faces("%Plane").size()
        n_cyl = result.faces("%Cylinder").size()
        assert n_faces == 8, f"Total faces: expected 8 (6 sides + top + bottom), got {n_faces}"
        assert n_planar == 8, f"Planar faces: expected 8, got {n_planar}"
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        # Volume: prism volume = area(2D polygon) * height
        def polygon_area(poly_pts):
            area2 = 0.0
            for i in range(len(poly_pts)):
                x1, y1 = poly_pts[i]
                x2, y2 = poly_pts[(i + 1) % len(poly_pts)]
                area2 += x1 * y2 - x2 * y1
            return abs(area2) * 0.5
    
        base_area = polygon_area(pts)
        exp_vol = base_area * extrude_h
        got_vol = solid.Volume()
        # Use relative tolerance because numbers are small
        rel_err = abs(got_vol - exp_vol) / (exp_vol if exp_vol != 0 else 1.0)
        assert rel_err < 1e-4, f"Volume: expected {exp_vol}, got {got_vol} (rel err {rel_err})"
    
        # Center should be centered in X about 0 for this symmetric construction
        c = solid.Center()
        assert abs(c.x - 0.0) < 1e-6, f"Center X symmetry: expected ~0, got {c.x}"
        # Z center should be at extrude_h/2 because extrude from z=0 to z=H
        assert abs(c.z - extrude_h / 2.0) < 1e-6, f"Center Z: expected {extrude_h/2.0}, got {c.z}"
    
        # Top face should exist at z=extrude_h and be planar
        top_faces = result.faces(">Z")
        assert top_faces.size() == 1, f"Top faces count: expected 1, got {top_faces.size()}"
        top_bb_c = top_faces.val().CenterOfBoundBox()
        assert abs(top_bb_c.z - extrude_h) < 1e-5, f"Top face Z: expected {extrude_h}, got {top_bb_c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681547/gpt_generated.stl')
