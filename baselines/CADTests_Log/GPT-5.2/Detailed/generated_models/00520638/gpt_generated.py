import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} | "
            f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
            f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
        )
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.10769
        W = 0.474725
        H = 0.18989
    
        cyl_d = 0.5 * L
        cyl_r = cyl_d / 2
        cyl_h = W
    
        conn_xy = cyl_d
        conn_h = cyl_h / 2
    
        inner_d = 0.194358
        inner_r = inner_d / 2
        inner_box_side = inner_d
    
        # Cylinder placement: partially protrude from base (offset in +X)
        protrude = 0.20 * cyl_r
        cyl_cx = (L / 2 - cyl_r) + protrude
        cyl_cy = 0.0
    
        # Arm polyline points (in XY), as provided
        arm_pts = [(0.0, 0.316484), (-0.056, 0.483119), (L / 2, 0.613244), (L / 2, 0.434708)]
    
        # --- Step 1: Base box (centered) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Base box] BB: {_bb_str(bb)}")
        print(f"[Step 1 - Base box] Expected lens: L={L}, W={W}, H={H}")
        print(f"[Step 1 - Base box] Volume={result.val().Volume():.9f}, expected={L*W*H:.9f}")
        print(f"[Step 1 - Base box] Faces={result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen-L)<1e-6 and abs(bb.ylen-W)<1e-6 and abs(bb.zlen-H)<1e-6 else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Add main cylinder on top of base ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cyl_cx, cyl_cy)
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        base_z_top = H / 2
        expected_zmax = base_z_top + cyl_h
        print(f"[Step 2 - Add cylinder] BB: {_bb_str(bb)}")
        print(f"[Step 2 - Add cylinder] zmax={bb.zmax:.6f}, expected ~ {expected_zmax:.6f}")
        print(f"[Step 2 - Add cylinder] Volume={result.val().Volume():.9f}")
        print(f"[Step 2 - Add cylinder] CylFaces={result.faces('%Cylinder').size()} (expected >=1)")
        print(f"[Step 2 - Add cylinder] {'PASS' if abs(bb.zmax-expected_zmax)<1e-6 else 'MISMATCH: cylinder height/placement'}")
    
        # --- Step 3: Add connector box on top of cylinder, centered on cylinder ---
        # Build connector by explicit global placement: create on XY and translate to correct XYZ.
        # Connector bottom Z is base_z_top + cyl_h.
        conn_bottom_z = base_z_top + cyl_h
        connector = (
            cq.Workplane("XY")
            .rect(conn_xy, conn_xy)
            .extrude(conn_h, combine=False)
            .translate((cyl_cx, cyl_cy, conn_bottom_z))
        )
        result = result.union(connector)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        expected_zmax2 = base_z_top + cyl_h + conn_h
        print(f"[Step 3 - Add connector] BB: {_bb_str(bb)}")
        print(f"[Step 3 - Add connector] zmax={bb.zmax:.6f}, expected ~ {expected_zmax2:.6f}")
        print(f"[Step 3 - Add connector] Volume={result.val().Volume():.9f}")
        print(f"[Step 3 - Add connector] Solids={result.solids().size()} (expected 1)")
        print(f"[Step 3 - Add connector] {'PASS' if abs(bb.zmax-expected_zmax2)<1e-6 and result.solids().size()==1 else 'MISMATCH: connector union'}")
    
        # --- Step 4: Subtract inner cylinder using explicit cutter solid in global coordinates ---
        # Make a tall cylinder centered at intended hole axis (cyl_cx, cyl_cy) spanning entire part.
        zmin = result.val().BoundingBox().zmin
        zmax = result.val().BoundingBox().zmax
        cut_h = (zmax - zmin) + 0.2
        cut_center_z = (zmin + zmax) / 2
    
        cyl_cutter = (
            cq.Workplane("XY")
            .circle(inner_r)
            .extrude(cut_h, combine=False)
            .translate((cyl_cx, cyl_cy, cut_center_z - cut_h/2))
        )
    
        vol_before_cyl_cut = result.val().Volume()
        result = result.cut(cyl_cutter)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol_after_cyl_cut = result.val().Volume()
        print(f"[Step 4 - Inner cylinder cut] BB: {_bb_str(bb)}")
        print(f"[Step 4 - Inner cylinder cut] Volume before={vol_before_cyl_cut:.9f}, after={vol_after_cyl_cut:.9f}, delta={vol_after_cyl_cut-vol_before_cyl_cut:.9f}")
        print(f"[Step 4 - Inner cylinder cut] CylFaces={result.faces('%Cylinder').size()}")
        print(f"[Step 4 - Inner cylinder cut] {'PASS' if vol_after_cyl_cut < vol_before_cyl_cut - 1e-8 else 'MISMATCH: cut did not remove volume'}")
    
        # --- Step 5: Subtract inner box (square prism) also using explicit cutter ---
        box_cutter = (
            cq.Workplane("XY")
            .rect(inner_box_side, inner_box_side)
            .extrude(cut_h, combine=False)
            .translate((cyl_cx, cyl_cy, cut_center_z - cut_h/2))
        )
    
        vol_before_box_cut = result.val().Volume()
        result = result.cut(box_cutter)
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol_after_box_cut = result.val().Volume()
        print(f"[Step 5 - Inner box cut] BB: {_bb_str(bb)}")
        print(f"[Step 5 - Inner box cut] Volume before={vol_before_box_cut:.9f}, after={vol_after_box_cut:.9f}, delta={vol_after_box_cut-vol_before_box_cut:.9f}")
        print(f"[Step 5 - Inner box cut] Faces={result.faces().size()}")
        print(f"[Step 5 - Inner box cut] {'PASS' if vol_after_box_cut < vol_before_box_cut - 1e-8 else 'MISMATCH: box cut did not remove volume'}")
    
        # --- Step 6: Create arm profile and extrude along base width ---
        arm_profile = (
            cq.Workplane("XZ")
            .moveTo(arm_pts[0][0], arm_pts[0][1])
            .lineTo(arm_pts[1][0], arm_pts[1][1])
            .lineTo(arm_pts[2][0], arm_pts[2][1])
            .lineTo(arm_pts[3][0], arm_pts[3][1])
            .close()
            .extrude(W, combine=False)
            .translate((0, -W/2, 0))
        )
    
        # --- Debug: Step 6 ---
        bb_arm = arm_profile.val().BoundingBox()
        print(f"[Step 6 - Arm] Arm BB: {_bb_str(bb_arm)}")
        print(f"[Step 6 - Arm] Arm faces={arm_profile.faces().size()}, solids={arm_profile.solids().size()}")
        print(f"[Step 6 - Arm] {'PASS' if abs(bb_arm.ylen - W) < 1e-6 else 'MISMATCH: arm extrusion not along base width'}")
    
        # --- Step 7: Union arm ---
        result = result.union(arm_profile)
    
        # --- Debug: Step 7 ---
        bb = result.val().BoundingBox()
        print(f"[Step 7 - Union arm] BB: {_bb_str(bb)}")
        print(f"[Step 7 - Union arm] Volume={result.val().Volume():.9f}")
        print(f"[Step 7 - Union arm] Solids={result.solids().size()} (expected 1)")
        print(f"[Step 7 - Union arm] {'PASS' if result.solids().size()==1 else 'MISMATCH: multiple solids after union'}")
    
        # --- Step 8: Rotate and translate to positive XY quadrant ---
        result = result.rotate((0, 0, 0), (0, 0, 1), 90)
        bb_rot = result.val().BoundingBox()
        result = result.translate((-bb_rot.xmin, -bb_rot.ymin, 0))
    
        # --- Debug: Step 8 ---
        bb = result.val().BoundingBox()
        print(f"[Step 8 - Transform] BB: {_bb_str(bb)}")
        print(f"[Step 8 - Transform] Volume={result.val().Volume():.9f}")
        print(f"[Step 8 - Transform] {'PASS' if abs(bb.xmin) < 1e-6 and abs(bb.ymin) < 1e-6 else 'MISMATCH: translation'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert vol_after_cyl_cut < vol_before_cyl_cut - 1e-8, (
            f"Inner cylinder cut did not reduce volume: before={vol_before_cyl_cut}, after={vol_after_cyl_cut}"
        )
        assert vol_after_box_cut < vol_before_box_cut - 1e-8, (
            f"Inner box cut did not reduce volume: before={vol_before_box_cut}, after={vol_after_box_cut}"
        )
    
        assert result.faces("%Cylinder").size() >= 1, (
            f"Expected at least 1 cylindrical face in final model, got {result.faces('%Cylinder').size()}"
        )
    
        assert abs(bb.xmin) < 1e-3, f"Expected xmin ~ 0 after translation, got {bb.xmin}"
        assert abs(bb.ymin) < 1e-3, f"Expected ymin ~ 0 after translation, got {bb.ymin}"
    
        # Height sanity: should exceed base height (we have cylinder+connector)
        assert bb.zlen > (H + 0.25 * W), f"Expected zlen > {H + 0.25*W}, got {bb.zlen}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520638/gpt_generated.stl')
