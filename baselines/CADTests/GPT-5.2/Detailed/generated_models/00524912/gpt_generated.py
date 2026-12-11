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
        # --- Parameters (units as provided) ---
        # Larger rectangle (door): in XY, extruded in +Z
        L_big = 0.416808   # X length
        W_big = 0.033235   # Y width
        H_big = 0.75       # Z height
    
        # Smaller rectangle (hinge leaf): positioned in YZ, extruded along X (thickness)
        L_small = 0.211685
        W_small = 0.065736
        H_small = 0.411987
    
        padding_z = 0.0065309
    
        # Map hinge dimensions so its main face lies in the YZ plane:
        # X thickness = H_small, Y extent = W_small, Z extent = L_small
        T_hinge = H_small
        Y_hinge = W_small
        Z_hinge = L_small
    
        # --- Step 1: Door block (bottom on XY plane, centered in X and Y) ---
        door = cq.Workplane("XY").box(L_big, W_big, H_big, centered=(True, True, False))
    
        # --- Step 2: Hinge block (YZ-oriented face; build centered then translate) ---
        hinge = cq.Workplane("XY").box(T_hinge, Y_hinge, Z_hinge, centered=(True, True, True))
    
        # --- Step 3: Position hinge to connect at one door edge with Z padding ---
        # Touch at door's +X face (x=+L_big/2)
        hx = (L_big / 2.0) + (T_hinge / 2.0)
        hy = 0.0
        hz = padding_z + (Z_hinge / 2.0)
        hinge = hinge.translate((hx, hy, hz))
    
        # --- Step 4: Union into final result ---
        result = door.union(hinge)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall bounding box
        exp_xlen = L_big + T_hinge  # extends to the right by hinge thickness
        exp_ylen = max(W_big, Y_hinge)
        exp_zmax = max(H_big, padding_z + Z_hinge)
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"Overall Z max: expected {exp_zmax}, got {bb.zmax}"
    
        # Volume should be sum of two boxes (they only touch; no overlap)
        v_door = L_big * W_big * H_big
        v_hinge = T_hinge * Y_hinge * Z_hinge
        v_exp = v_door + v_hinge
        v_act = solid.Volume()
        assert abs(v_act - v_exp) / v_exp < 1e-6, f"Volume: expected {v_exp}, got {v_act}"
    
        # Ensure hinge is on +X side and present above padding
        eps = 1e-6
        p_in_hinge = (L_big / 2.0 + T_hinge * 0.5, 0.0, padding_z + Z_hinge * 0.5)
        assert solid.isInside(p_in_hinge, tolerance=1e-6), (
            f"Hinge presence: expected point {p_in_hinge} to be inside the solid"
        )
    
        # Ensure padding is respected: point just below hinge bottom (but inside door region in X/Y) should be inside door;
        # and point in hinge X/Y footprint but just below padding should be outside hinge (still inside door only if within door Y).
        p_below_hinge = (L_big / 2.0 + T_hinge * 0.5, 0.0, padding_z - 1e-4)
        # Below hinge is outside overall solid because door does not extend into hinge X region
        assert not solid.isInside(p_below_hinge, tolerance=1e-6), (
            f"Padding/attachment: expected point {p_below_hinge} to be outside the solid (below hinge, beyond door X)"
        )
    
        # Check intended contact plane exists at x = +L_big/2 by intersecting a line that crosses from door into hinge.
        # A line along +X starting slightly inside the door at the hinge Z band should intersect at least two faces
        # (enter/exit), and importantly it must travel through both door and hinge volumes.
        z_line = padding_z + Z_hinge * 0.5
        y_line = 0.0
        start_point = (L_big / 2.0 - 1e-4, y_line, z_line)
        faces_hit = solid.facesIntersectedByLine(start_point, (1, 0, 0), tol=1e-6)
        assert len(faces_hit) >= 2, (
            f"Line intersection: expected >=2 faces hit crossing solids, got {len(faces_hit)}"
        )
    
        # Face-type sanity: only planar faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"Face types: expected all planar, got {plane_faces}/{total_faces} planar"
    
        # Planar face count is kernel-dependent for touching unions; assert within a reasonable range.
        assert 12 <= plane_faces <= 20, f"Planar faces: expected 12..20 for two touching boxes, got {plane_faces}"
    
        # "Approximately half" dimension intent (as given, only length is ~half; width is ~2x)
        r_len = L_small / L_big
        assert 0.45 <= r_len <= 0.60, f"Length ratio small/big: expected ~0.5 (0.45..0.60), got {r_len}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00524912/gpt_generated.stl')
