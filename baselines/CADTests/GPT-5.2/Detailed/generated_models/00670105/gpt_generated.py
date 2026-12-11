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
        rect_h = 0.2727275
        rect_len = 0.477273
        tri_base = 0.204545
        prism_w = 0.75  # extrusion distance along Z
    
        # Choose a consistent interpretation for the triangle height:
        # The prompt specifies only the triangle base length; to make a definite model,
        # set the apex at the midpoint of the rectangle top edge raised by half the rectangle height.
        tri_h = rect_h / 2.0
    
        # Derived coordinates for the 2D profile in XY (center rectangle at origin)
        xL = -rect_len / 2.0
        xR =  rect_len / 2.0
        yB = -rect_h / 2.0
        yT =  rect_h / 2.0
    
        xbL = -tri_base / 2.0
        xbR =  tri_base / 2.0
        yA  = yT + tri_h
    
        # --- Step 1: Create the pentagon profile (rectangle + roof triangle) ---
        # Vertex order (counterclockwise):
        # bottom-left -> bottom-right -> top-right -> right-base-of-triangle -> apex -> left-base-of-triangle -> top-left -> close
        profile = (
            cq.Workplane("XY")
            .moveTo(xL, yB)
            .lineTo(xR, yB)
            .lineTo(xR, yT)
            .lineTo(xbR, yT)
            .lineTo(0.0, yA)
            .lineTo(xbL, yT)
            .lineTo(xL, yT)
            .close()
        )
    
        # --- Step 2: Extrude to create the pentagonal prism ---
        result = profile.extrude(prism_w)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall bounding box:
        # X span is rectangle length; Y span is rect_h + tri_h; Z span is prism_w (extrude from z=0 to z=prism_w)
        exp_x = rect_len
        exp_y = rect_h + tri_h
        exp_z = prism_w
    
        assert abs(bb.xlen - exp_x) < TOL, f"BB X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BB Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BB Z length: expected {exp_z}, got {bb.zlen}"
    
        # Check placement: profile is centered in X, rectangle centered in Y, extrude starts at Z=0
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        exp_y_center = (yB + yA) / 2.0
        assert abs((bb.ymin + bb.ymax) / 2.0 - exp_y_center) < TOL, (
            f"BB Y center: expected {exp_y_center}, got {(bb.ymin + bb.ymax)/2.0}"
        )
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - prism_w) < TOL, f"BB zmax: expected {prism_w}, got {bb.zmax}"
    
        # Face counts for a prism with a 7-vertex polygon profile:
        # 2 planar end faces + 7 planar side faces = 9 planar faces total
        # (No cylindrical faces expected)
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert planar_faces == 9, f"Planar face count: expected 9, got {planar_faces}"
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Volume = area(profile) * prism_w
        # Compute 2D polygon area via shoelace on the defined vertices
        pts = np.array([
            [xL,  yB],
            [xR,  yB],
            [xR,  yT],
            [xbR, yT],
            [0.0, yA],
            [xbL, yT],
            [xL,  yT],
        ], dtype=float)
        x = pts[:, 0]
        y = pts[:, 1]
        area2d = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        exp_vol = area2d * prism_w
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-3, (
            f"Volume: expected {exp_vol}, got {actual_vol}"
        )
    
        # Vertex checks (ensure apex and triangle base corners exist on the bottom face at z=0)
        # We'll select vertices on the bottom face and check that expected extreme points are present.
        bottom_verts = result.faces("<Z").vertices().vals()
        bottom_xy = {(round(v.X, 6), round(v.Y, 6)) for v in bottom_verts}
    
        expected_pts = [
            (xL, yB),
            (xR, yB),
            (xR, yT),
            (xbR, yT),
            (0.0, yA),
            (xbL, yT),
            (xL, yT),
        ]
        for (ex, ey) in expected_pts:
            key = (round(ex, 6), round(ey, 6))
            assert key in bottom_xy, f"Bottom profile vertex missing: expected ({ex}, {ey})"
    
        # Symmetry check in X: center of mass should have x ~= 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass x: expected 0, got {com.x}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670105/gpt_generated.stl')
