import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        W = 60.0          # overall width (X direction)
        H = 40.0          # overall height (Y direction)
        cut = 12.0        # size of the corner cuts (both in X and Y, on the top corners)
        T = 3.0           # extrusion thickness (Z)
    
        # Tolerances
        TOL = 1e-2
    
        # -----------------------------
        # Step 1: 2D irregular hexagon profile (rectangle with top corners cut off)
        # Coordinates (centered about origin):
        # Rectangle corners would be: (-W/2,-H/2), (W/2,-H/2), (W/2,H/2), (-W/2,H/2)
        # Cut top-right corner: replace (W/2,H/2) with (W/2-cut, H/2) and (W/2, H/2-cut)
        # Cut top-left corner:  replace (-W/2,H/2) with (-W/2+cut, H/2) and (-W/2, H/2-cut)
        x0, x1 = -W/2, W/2
        y0, y1 = -H/2, H/2
    
        # Ensure cuts are valid
        cut = min(cut, (W/2) - 0.1, (H/2) - 0.1)
    
        pts = [
            (x0, y0),             # bottom-left
            (x1, y0),             # bottom-right
            (x1, y1 - cut),       # up right side
            (x1 - cut, y1),       # along top after chamfer
            (x0 + cut, y1),       # across top
            (x0, y1 - cut),       # down left chamfer
            # close() returns to first point
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .lineTo(*pts[5])
            .close()
        )
    
        # --- Debug: Step 1 ---
        # We only have wires at this stage (no solid volume).
        wires_count = profile.wires().size()
        edges_count = profile.edges().size()
        verts_count = profile.vertices().size()
        print("[Step 1 - 2D profile] wires:", wires_count, "(expected: 1)")
        print("[Step 1 - 2D profile] edges:", edges_count, "(expected: 6)")
        print("[Step 1 - 2D profile] vertices:", verts_count, "(expected: 6)")
        print("[Step 1 - 2D profile] PASS/MISMATCH:",
              "PASS" if (wires_count == 1 and edges_count == 6 and verts_count == 6) else "MISMATCH: profile topology not hexagonal")
    
        # -----------------------------
        # Step 2: Extrude into a tile
        result = profile.extrude(T)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        face_count = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        # Expected 2 "top/bottom" planar faces + 6 planar side faces = 8 planar faces total
        expected_planar_faces = 8
    
        # Compute expected volume from polygon area * thickness
        # Polygon area (shoelace) using pts in order (without repeating first at end)
        def poly_area(poly):
            s = 0.0
            for i in range(len(poly)):
                x_i, y_i = poly[i]
                x_j, y_j = poly[(i + 1) % len(poly)]
                s += x_i * y_j - x_j * y_i
            return abs(s) / 2.0
    
        expected_area = poly_area(pts)
        expected_vol = expected_area * T
    
        print(f"[Step 2 - Extrude] BoundingBox (x,y,z)=({bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}) "
              f"(expected approx: {W:.2f}, {H:.2f}, {T:.2f})")
        print(f"[Step 2 - Extrude] Volume={vol:.2f}, expected~{expected_vol:.2f} (area {expected_area:.2f} * T {T:.2f})")
        print(f"[Step 2 - Extrude] Faces total={face_count} (expected: 8 for a prismatic hex tile)")
        print(f"[Step 2 - Extrude] Planar faces={planar_faces} (expected: {expected_planar_faces})")
        print(f"[Step 2 - Extrude] Cylindrical faces={cyl_faces} (expected: 0)")
        print("[Step 2 - Extrude] PASS/MISMATCH:",
              "PASS" if (abs(bb.zlen - T) < TOL and planar_faces == expected_planar_faces and cyl_faces == 0) else "MISMATCH: extrusion not as expected")
    
        # -----------------------------
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - W) < 0.2, f"X size: expected ~{W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < 0.2, f"Y size: expected ~{H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Thickness (Z): expected {T}, got {bb.zlen}"
    
        # Topology checks
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
        assert final.faces().size() == 8, f"Faces: expected 8 (2 caps + 6 sides), got {final.faces().size()}"
        assert final.faces("%Plane").size() == 8, f"Planar faces: expected 8, got {final.faces('%Plane').size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Ensure exactly one top and one bottom face parallel to XY (faces with normals +/-Z)
        assert final.faces("+Z").size() == 1, f"Top (+Z) faces: expected 1, got {final.faces('+Z').size()}"
        assert final.faces("-Z").size() == 1, f"Bottom (-Z) faces: expected 1, got {final.faces('-Z').size()}"
    
        # Volume check (within a small relative tolerance)
        vol = solid.Volume()
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol > 0 else 0.0
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {vol} (rel err {rel_err})"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681547/gpt_generated.stl')
