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
        # --- Parameters (units as given in prompt) ---
        r_outer = 0.18
        r_inner = 0.179  # marginally smaller
    
        # Minor sector angle (not specified in prompt); choose a minor sector
        sector_angle_deg = 40.0  # < 180
    
        path_w = 0.0075
        path_h = 0.750037
        path_center_x = -0.00375
        path_center_y = 0.0
    
        translate_vec = (0.180047, -0.375015, 0.0)
        rot_deg = 180.0
    
        # --- Step 1: Path wire on XY plane (rectangle), centered at (-0.00375, 0) ---
        path_wire = (
            cq.Workplane("XY")
            .center(path_center_x, path_center_y)
            .rect(path_w, path_h)
            .wire()
            .val()
        )
    
        # --- Step 2/3: Outer and inner sector profiles on XZ plane swept along same path ---
        half_ang = sector_angle_deg / 2.0
    
        def sector_sweep(radius: float) -> cq.Workplane:
            x0 = radius * math.cos(math.radians(-half_ang))
            z0 = radius * math.sin(math.radians(-half_ang))
            x1 = radius * math.cos(math.radians(+half_ang))
            z1 = radius * math.sin(math.radians(+half_ang))
            xm = radius * math.cos(math.radians(0.0))
            zm = radius * math.sin(math.radians(0.0))
    
            return (
                cq.Workplane("XZ")
                .moveTo(0, 0)
                .lineTo(x0, z0)
                .threePointArc((xm, zm), (x1, z1))
                .close()
                .sweep(path_wire, makeSolid=True, isFrenet=False)
            )
    
        outer = sector_sweep(r_outer)
        inner = sector_sweep(r_inner)
    
        result = outer.cut(inner)
    
        # --- Step 4: Final transform (rotate 180° about global Z, then translate) ---
        result = result.rotate((0, 0, 0), (0, 0, 1), rot_deg).translate(translate_vec)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box expectations (empirically for this kind of rectangular closed-wire sweep):
        expected_ylen = path_h + 2.0 * r_outer
        expected_xlen = path_w + 2.0 * r_outer
    
        assert abs(bb.ylen - expected_ylen) < 5 * TOL, (
            f"Y length: expected ~{expected_ylen}, got {bb.ylen}"
        )
        assert abs(bb.xlen - expected_xlen) < 5 * TOL, (
            f"X length: expected ~{expected_xlen}, got {bb.xlen}"
        )
    
        expected_zlen = 2.0 * r_outer * math.sin(math.radians(half_ang))
        assert abs(bb.zlen - expected_zlen) < 0.02, (
            f"Z length: expected ~{expected_zlen}, got {bb.zlen}"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces should exist (inner + outer curved faces)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected at least 2, got {cyl_faces}"
    
        # Volume should exactly match outer - inner (same transforms applied)
        # Build transformed outer/inner solids for comparison
        outer_t = outer.rotate((0, 0, 0), (0, 0, 1), rot_deg).translate(translate_vec).val()
        inner_t = inner.rotate((0, 0, 0), (0, 0, 1), rot_deg).translate(translate_vec).val()
    
        expected_vol = outer_t.Volume() - inner_t.Volume()
        actual_vol = solid.Volume()
    
        assert expected_vol > 0, f"Expected volume should be positive, got {expected_vol}"
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected outer-inner = {expected_vol:.9g}, got {actual_vol:.9g}"
        )
    
        # COM sanity (generous bounds, but should be near translation in Y due to symmetry)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - translate_vec[0]) < 0.25, f"COM.x: expected within 0.25 of {translate_vec[0]}, got {com.x}"
        assert abs(com.y - translate_vec[1]) < 0.25, f"COM.y: expected within 0.25 of {translate_vec[1]}, got {com.y}"
        assert abs(com.z - translate_vec[2]) < 0.05, f"COM.z: expected within 0.05 of {translate_vec[2]}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00684841/gpt_generated.stl')
