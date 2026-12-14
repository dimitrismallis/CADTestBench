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
        L = 1.0      # overall length (X)
        W = 0.1      # overall width  (Y)
        H = 1.25     # overall height (Z)
    
        # "Extrude this rectangle slightly" -> small extra height on top
        extra = 0.02  # slight extrusion height
    
        # Rectangular hole dims
        hole_L = 0.5
        hole_W = 0.1      # matches prism width; we will cut through all in Y (= W)
        hole_H = 0.075
    
        bottom_padding = 0.25  # from base of prism to bottom of hole
    
        # Visualization translation
        tvec = (0.15, -0.07, 0.03)
    
        # --- Step 1: Base rectangular prism 1 x 0.1 x 1.25 (centered on origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Slight extra extrusion from the top face (keeps XY size) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").rect(L, W).extrude(extra)
    
        # --- Step 3: Cut rectangular hole, centered in X, through the width (Y) ---
        hole_center_z = (-H / 2.0 + bottom_padding) + hole_H / 2.0
        tool_extrude_y = W * 3.0  # ensure it spans fully through the body width
    
        cut_tool = (
            cq.Workplane("XZ", origin=(0, 0, hole_center_z))
            .rect(hole_L, hole_H)
            .extrude(tool_extrude_y)                   # along +Y
            .translate((0, -tool_extrude_y / 2.0, 0))  # center around Y=0
        )
        result = result.cut(cut_tool)
    
        # --- Step 4: Translate whole structure slightly for visualization ---
        result = result.translate(tvec)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should include slight extra extrusion in Z, and unchanged X/Y
        exp_x = L
        exp_y = W
        exp_z = H + extra
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z: expected {exp_z}, got {bb.zlen}"
    
        # Center checks: X and Y remain symmetric; Z centroid shifts by extra/2 due to top-only extrusion
        c = solid.Center()
        exp_cx = tvec[0]
        exp_cy = tvec[1]
        exp_cz = tvec[2] + extra / 2.0
        assert abs(c.x - exp_cx) < TOL, f"Center X after translate: expected {exp_cx}, got {c.x}"
        assert abs(c.y - exp_cy) < TOL, f"Center Y after translate: expected {exp_cy}, got {c.y}"
        assert abs(c.z - exp_cz) < TOL, f"Center Z after translate: expected {exp_cz}, got {c.z}"
    
        # Volume check: base + extra slab - rectangular through-slot
        base_vol = L * W * H
        extra_vol = L * W * extra
        hole_vol = hole_L * W * hole_H
        exp_vol = base_vol + extra_vol - hole_vol
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) < 5e-4, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # No cylindrical faces (everything should be planar)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Planar faces should be >= 10 after adding top extrusion and creating a through-slot
        pl_faces = result.faces("%Plane").size()
        assert pl_faces >= 10, f"Planar faces: expected >= 10 after cut/extrude, got {pl_faces}"
    
        # Verify the hole exists at intended location using point-inside tests.
        hole_bottom_z_t = (-H / 2.0 + bottom_padding) + tvec[2]
        hole_center_z_t = hole_center_z + tvec[2]
    
        in_void = (tvec[0], tvec[1], hole_center_z_t)
        assert not solid.isInside(in_void, tolerance=1e-6), (
            f"Hole existence: expected point {in_void} to be in void (not inside solid), but isInside returned True"
        )
    
        below = (tvec[0], tvec[1], hole_bottom_z_t - 0.01)
        assert solid.isInside(below, tolerance=1e-6), (
            f"Bottom padding: expected point {below} to be inside solid (below hole), but isInside returned False"
        )
    
        just_in_hole = (tvec[0], tvec[1], hole_bottom_z_t + 0.01)
        assert not solid.isInside(just_in_hole, tolerance=1e-6), (
            f"Bottom padding/hole: expected point {just_in_hole} to be in void, but isInside returned True"
        )
    
        outside_x = (tvec[0] + (hole_L / 2.0 + 0.05), tvec[1], hole_center_z_t)
        assert solid.isInside(outside_x, tolerance=1e-6), (
            f"Hole boundary: expected point {outside_x} to be inside solid, but isInside returned False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521025/gpt_generated.stl')
