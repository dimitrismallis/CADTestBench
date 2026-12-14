import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        H = 80.0          # vertical leg height (dominant)
        tV = 14.0         # vertical leg thickness (X)
        tH = 12.0         # horizontal leg thickness (Y)
        Lh = 28.0         # horizontal leg length to the left (smaller than H)
        bulge = 3.0       # curvature magnitude on right side of vertical leg (via cylindrical cut)
        Z = 12.0          # extrusion thickness (Z)
    
        # --- Step 1: Build a robust planar L-shaped face (union of two rectangles) using Sketch ---
        # Vertical leg rectangle centered at (0, H/2)
        # Horizontal leg rectangle centered at (-Lh/2, tH/2), length (tV + Lh) and height tH
        horiz_len = tV + Lh
    
        sk = (
            cq.Sketch()
            .rect(tV, H).moved(0, H/2.0)                 # vertical leg
            .rect(horiz_len, tH).moved(-Lh/2.0, tH/2.0)  # horizontal leg
            .assemble()
        )
    
        profile = cq.Workplane("XY").placeSketch(sk)
    
        # --- Step 2: Extrude to 3D ---
        base = profile.extrude(Z)
    
        # --- Step 3: Add slight curvature by cutting with a large-radius cylinder (concave curve) ---
        R = 120.0
        xR = tV / 2.0
        cyl_center_x = xR + R - bulge
        cyl_center_y = H * 0.55
    
        cutter = (
            cq.Workplane("XY")
            .center(cyl_center_x, cyl_center_y)
            .circle(R)
            .extrude(Z)
        )
    
        result = base.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_xmin = -(tV / 2.0 + Lh)
        exp_xmax = +(tV / 2.0)
        exp_ymin = 0.0
        exp_ymax = H
        exp_zmin = 0.0
        exp_zmax = Z
    
        assert abs(bb.xmin - exp_xmin) < TOL, f"BB xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < TOL, f"BB xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < TOL, f"BB ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"BB ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - exp_zmin) < TOL, f"BB zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"BB zmax: expected {exp_zmax}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Top/bottom planar faces parallel to XY exist (could be more than 2 due to cut splitting)
        assert result.faces("|Z").size() >= 2, f"Planar XY faces (|Z): expected >=2, got {result.faces('|Z').size()}"
    
        # Volume consistency for prismatic extrude:
        # Volume = (sum area of all top faces at >Z) * Z
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) >= 1, f"Top faces (>Z): expected >=1, got {len(top_faces)}"
        sum_top_area = sum(abs(f.Area()) for f in top_faces)
        expected_vol = sum_top_area * Z
        actual_vol = abs(solid.Volume())
        rel_err = abs(actual_vol - expected_vol) / max(expected_vol, 1e-9)
        assert rel_err < 1e-3, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Curvature evidence: at least one cylindrical face should exist from the cylindrical cut
        n_cyl_faces = result.faces("%Cylinder").size()
        assert n_cyl_faces >= 1, f"Cylindrical faces: expected >=1 from curved cut, got {n_cyl_faces}"
    
        # Proportion check: horizontal section significantly smaller than vertical
        assert Lh <= 0.45 * H, f"Proportion: expected Lh <= 0.45*H; got Lh={Lh}, H={H}"
    
        # Z center should be at Z/2 for uniform extrusion
        c = solid.Center()
        assert abs(c.z - Z / 2.0) < TOL, f"Center Z: expected {Z/2.0}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00995733/gpt_generated.stl')
