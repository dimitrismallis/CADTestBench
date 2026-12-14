import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        length = 1.10769
        width = 0.474725
        height = 0.18989
    
        outer_cyl_d = 0.5 * length
        outer_cyl_r = outer_cyl_d / 2.0
        outer_cyl_h = width
    
        conn_xy = outer_cyl_d
        conn_h = outer_cyl_h / 2.0
    
        inner_cyl_d = 0.194358
        inner_cyl_r = inner_cyl_d / 2.0
    
        arm_pts = [
            (0.0, 0.316484),
            (-0.056, 0.483119),
            (length / 2.0, 0.613244),
            (length / 2.0, 0.434708),
        ]
    
        # Requested final transform (not fully specified, choose a deterministic one)
        rot_deg = 90.0
        translate_vec = (0.25 * length, -0.15 * width, 0.10 * height)
    
        # --- Step 1: Base box (centered at origin) ---
        base = cq.Workplane("XY").box(length, width, height, centered=(True, True, True))
    
        # --- Step 2: Outer cylinder on top of base, partially protruding in +X ---
        cyl_offset_x = (length / 2.0) - (0.75 * outer_cyl_r)
        outer_cyl = (
            cq.Workplane("XY")
            .workplane(offset=height / 2.0)
            .center(cyl_offset_x, 0.0)
            .circle(outer_cyl_r)
            .extrude(outer_cyl_h, combine=False)
        )
    
        # --- Step 3: Connector box on top of cylinder ---
        connector = (
            cq.Workplane("XY")
            .workplane(offset=height / 2.0 + outer_cyl_h)
            .center(cyl_offset_x, 0.0)
            .box(conn_xy, conn_xy, conn_h, centered=(True, True, False), combine=False)
        )
    
        result = base.union(outer_cyl).union(connector)
    
        # --- Step 4: Subtract inner cylinder through cylinder+connector ---
        inner_cyl_cut = (
            cq.Workplane("XY")
            .workplane(offset=height / 2.0)
            .center(cyl_offset_x, 0.0)
            .circle(inner_cyl_r)
            .extrude(outer_cyl_h + conn_h + 0.05, combine=False)
        )
        result = result.cut(inner_cyl_cut)
    
        # --- Step 5: Subtract inner box key through center ---
        inner_box_cut = (
            cq.Workplane("XY")
            .workplane(offset=height / 2.0)
            .center(cyl_offset_x, 0.0)
            .rect(inner_cyl_d, inner_cyl_d)
            .extrude(outer_cyl_h + conn_h + 0.05, combine=False)
        )
        result = result.cut(inner_box_cut)
    
        # --- Step 6: Add arm from polyline, extruded along width (use Z extrusion distance=width) ---
        # To guarantee fusion: center the arm profile over the base (translate profile centroid to (0,0))
        # and place the arm so its Z span overlaps the base (center around Z=0).
        xs = [p[0] for p in arm_pts]
        ys = [p[1] for p in arm_pts]
        arm_cx = 0.5 * (min(xs) + max(xs))
        arm_cy = 0.5 * (min(ys) + max(ys))
    
        arm_profile = (
            cq.Workplane("XY")
            .moveTo(arm_pts[0][0] - arm_cx, arm_pts[0][1] - arm_cy)
            .lineTo(arm_pts[1][0] - arm_cx, arm_pts[1][1] - arm_cy)
            .lineTo(arm_pts[2][0] - arm_cx, arm_pts[2][1] - arm_cy)
            .lineTo(arm_pts[3][0] - arm_cx, arm_pts[3][1] - arm_cy)
            .close()
        )
    
        # Extrude +Z by 'width', then translate down so it spans [-width/2, +width/2]
        # This guarantees intersection with the base around Z=0 (base spans [-h/2, +h/2]).
        arm = arm_profile.extrude(width, combine=False).translate((0, 0, -width / 2.0))
    
        # Additionally translate arm slightly in Y to ensure it overlaps base width envelope if needed.
        arm = arm.translate((0, 0.0, 0))
    
        result = result.union(arm)
    
        # --- Step 7: Rotate and translate entire assembly ---
        result = result.rotate((0, 0, 0), (0, 0, 1), rot_deg).translate(translate_vec)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Must be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert solid.Volume() > 0, f"Volume: expected > 0, got {solid.Volume()}"
    
        # Size sanity checks
        min_x_expected = max(length, outer_cyl_d, conn_xy) * 0.90
        min_y_expected = max(width, conn_xy) * 0.90
        min_z_expected = max(height + outer_cyl_h + conn_h, width) * 0.90
        assert bb.xlen >= min_x_expected, f"BB XLen: expected >= {min_x_expected}, got {bb.xlen}"
        assert bb.ylen >= min_y_expected, f"BB YLen: expected >= {min_y_expected}, got {bb.ylen}"
        assert bb.zlen >= min_z_expected, f"BB ZLen: expected >= {min_z_expected}, got {bb.zlen}"
    
        # Cylindrical faces: at least outer + inner bore
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >= 2 (outer + inner), got {cyl_faces}"
    
        # Check inner bore and key void using transformed cylinder center
        def rotz90(x, y):
            return (-y, x)
    
        cx_local, cy_local = cyl_offset_x, 0.0
        cx_r, cy_r = rotz90(cx_local, cy_local)
        cx_w = cx_r + translate_vec[0]
        cy_w = cy_r + translate_vec[1]
    
        p_void = (cx_w, cy_w, (height / 2.0 + outer_cyl_h * 0.5) + translate_vec[2])
        assert not solid.isInside(p_void, tolerance=1e-6), f"Inner bore: expected void at {p_void}, but point is inside solid"
    
        p_solid = (cx_w + 0.95 * outer_cyl_r, cy_w, (height / 2.0 + outer_cyl_h * 0.5) + translate_vec[2])
        assert solid.isInside(p_solid, tolerance=1e-6), f"Outer cylinder wall: expected solid at {p_solid}, but point is outside solid"
    
        p_key_void = (cx_w + 0.45 * inner_cyl_d, cy_w, (height / 2.0 + outer_cyl_h + conn_h * 0.25) + translate_vec[2])
        assert not solid.isInside(p_key_void, tolerance=1e-6), f"Inner box cut: expected void at {p_key_void}, but point is inside solid"
    
        # Conservative volume lower bound
        base_vol = length * width * height
        inner_cyl_vol = math.pi * (inner_cyl_r ** 2) * (outer_cyl_h + conn_h)
        assert solid.Volume() > (base_vol - inner_cyl_vol) * 0.5, (
            f"Volume lower bound: expected > {(base_vol - inner_cyl_vol) * 0.5}, got {solid.Volume()}"
        )
    
        com = cq.Shape.centerOfMass(solid)
        assert bb.xmin - TOL <= com.x <= bb.xmax + TOL, f"CoM X: expected within [{bb.xmin},{bb.xmax}], got {com.x}"
        assert bb.ymin - TOL <= com.y <= bb.ymax + TOL, f"CoM Y: expected within [{bb.ymin},{bb.ymax}], got {com.y}"
        assert bb.zmin - TOL <= com.z <= bb.zmax + TOL, f"CoM Z: expected within [{bb.zmin},{bb.zmax}], got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520638/gpt_generated.stl')
