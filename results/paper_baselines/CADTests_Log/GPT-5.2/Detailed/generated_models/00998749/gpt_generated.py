import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # ----------------------------
        # Parameters (as given)
        # ----------------------------
        outer_x = 0.440093   # base width (X)
        outer_y = 0.143395   # base height (Y)
        base_z = 0.143395
    
        inner_given_w = 0.382387
        inner_given_l = 0.721321
    
        fillet_r = 0.017381
        wall_z = 0.131228
    
        tx_offset = -0.030417
        ty_offset = -0.030417 + 0.001564
    
        # Inner dimensions per prompt are inconsistent with outer. We interpret "length" as X, "width" as Y.
        inner_x_raw = inner_given_l
        inner_y_raw = inner_given_w
    
        # Ensure the ring exists and can accommodate the requested inside fillet:
        # need wall thickness >= fillet_r (practically >= 2*fillet_r for a nice radius on both sides).
        min_wall = max(2.0 * fillet_r, 1e-3)
    
        inner_x = min(inner_x_raw, outer_x - 2.0 * min_wall)
        inner_y = min(inner_y_raw, outer_y - 2.0 * min_wall)
    
        # If still invalid due to outer being very small, fall back to a safe inner that leaves min_wall each side.
        if inner_x <= 0 or inner_x >= outer_x:
            inner_x = outer_x - 2.0 * min_wall
        if inner_y <= 0 or inner_y >= outer_y:
            inner_y = outer_y - 2.0 * min_wall
    
        # ----------------------------
        # Step 1: Base
        # ----------------------------
        result = cq.Workplane("XY").rect(outer_x, outer_y).extrude(base_z)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = outer_x * outer_y * base_z
        print(f"[Step 1 - Base] BB=({bb1.xlen:.6f},{bb1.ylen:.6f},{bb1.zlen:.6f}) expected=({outer_x:.6f},{outer_y:.6f},{base_z:.6f})")
        print(f"[Step 1 - Base] Volume={vol1:.9f} expected={exp_vol1:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-outer_x)<1e-5 and abs(bb1.ylen-outer_y)<1e-5 and abs(bb1.zlen-base_z)<1e-5) else 'MISMATCH'}")
    
        # ----------------------------
        # Step 2: Walls as rectangular ring
        # ----------------------------
        wall_thick_x = (outer_x - inner_x) / 2.0
        wall_thick_y = (outer_y - inner_y) / 2.0
        print(f"[Step 2 - Walls sketch] Inner (x,y)=({inner_x:.6f},{inner_y:.6f}) "
              f"wall_thickness (x,y)=({wall_thick_x:.6f},{wall_thick_y:.6f}) "
              f"min_wall_target={min_wall:.6f} "
              f"{'PASS' if (inner_x < outer_x and inner_y < outer_y and wall_thick_x > 0 and wall_thick_y > 0) else 'MISMATCH'}")
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(outer_x, outer_y)
            .rect(inner_x, inner_y)
            .extrude(wall_z)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        print(f"[Step 2 - Walls extrude] BB=({bb2.xlen:.6f},{bb2.ylen:.6f},{bb2.zlen:.6f}) expected z={base_z+wall_z:.6f}")
        print(f"[Step 2 - Walls extrude] Volume={vol2:.9f}")
        print(f"[Step 2 - Walls extrude] Faces={result.faces().size()} | Cyl faces={result.faces('%Cylinder').size()}")
        print(f"[Step 2 - Walls extrude] PASS/MISMATCH (height): "
              f"{'PASS' if abs(bb2.zlen-(base_z+wall_z))<1e-5 else 'MISMATCH'}")
    
        # ----------------------------
        # Step 3: Fillet inside vertical edges (best effort: all vertical edges)
        # ----------------------------
        v_edges_before = result.edges("|Z").size()
        result = result.edges("|Z").fillet(fillet_r)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        cyl3 = result.faces("%Cylinder").size()
        v_edges_after = result.edges("|Z").size()
        print(f"[Step 3 - Fillet] Vertical edges before={v_edges_before}, after={v_edges_after}")
        print(f"[Step 3 - Fillet] BB=({bb3.xlen:.6f},{bb3.ylen:.6f},{bb3.zlen:.6f}) (should match Step 2)")
        print(f"[Step 3 - Fillet] Volume={vol3:.9f} (should be slightly less than Step 2)")
        print(f"[Step 3 - Fillet] Cyl faces={cyl3} (expect >0)")
        print(f"[Step 3 - Fillet] PASS/MISMATCH (BB unchanged): "
              f"{'PASS' if (abs(bb3.xlen-bb2.xlen)<1e-5 and abs(bb3.ylen-bb2.ylen)<1e-5 and abs(bb3.zlen-bb2.zlen)<1e-5) else 'MISMATCH'}")
    
        # ----------------------------
        # Step 4: Translate so bbox center matches target coordinates
        # ----------------------------
        bb_pre = result.val().BoundingBox()
        final_len = bb_pre.xlen
        final_wid = bb_pre.ylen
        final_hgt = bb_pre.zlen
    
        target_center = (
            final_len / 2.0 + tx_offset,
            final_wid / 2.0 + ty_offset,
            final_hgt / 2.0
        )
        pre_center = (
            (bb_pre.xmin + bb_pre.xmax) / 2.0,
            (bb_pre.ymin + bb_pre.ymax) / 2.0,
            (bb_pre.zmin + bb_pre.zmax) / 2.0
        )
        delta = (target_center[0] - pre_center[0],
                 target_center[1] - pre_center[1],
                 target_center[2] - pre_center[2])
        result = result.translate(delta)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        post_center = (
            (bb4.xmin + bb4.xmax) / 2.0,
            (bb4.ymin + bb4.ymax) / 2.0,
            (bb4.zmin + bb4.zmax) / 2.0
        )
        print(f"[Step 4 - Translate] Target bbox center={target_center}")
        print(f"[Step 4 - Translate] Pre bbox center={pre_center}")
        print(f"[Step 4 - Translate] Applied delta={delta}")
        print(f"[Step 4 - Translate] Post bbox center={post_center}")
        print(f"[Step 4 - Translate] PASS/MISMATCH (center match): "
              f"{'PASS' if (abs(post_center[0]-target_center[0])<1e-5 and abs(post_center[1]-target_center[1])<1e-5 and abs(post_center[2]-target_center[2])<1e-5) else 'MISMATCH'}")
    
        # ----------------------------
        # Final object verification
        # ----------------------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dims unchanged
        assert abs(bb.xlen - outer_x) < 1e-5, f"Overall X: expected {outer_x}, got {bb.xlen}"
        assert abs(bb.ylen - outer_y) < 1e-5, f"Overall Y: expected {outer_y}, got {bb.ylen}"
        assert abs(bb.zlen - (base_z + wall_z)) < 1e-5, f"Overall Z: expected {base_z+wall_z}, got {bb.zlen}"
    
        # Single solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        # BBox center equals target
        bbox_center = (
            (bb.xmin + bb.xmax) / 2.0,
            (bb.ymin + bb.ymax) / 2.0,
            (bb.zmin + bb.zmax) / 2.0
        )
        assert abs(bbox_center[0] - target_center[0]) < 1e-5, f"BBox center X: expected {target_center[0]}, got {bbox_center[0]}"
        assert abs(bbox_center[1] - target_center[1]) < 1e-5, f"BBox center Y: expected {target_center[1]}, got {bbox_center[1]}"
        assert abs(bbox_center[2] - target_center[2]) < 1e-5, f"BBox center Z: expected {target_center[2]}, got {bbox_center[2]}"
    
        # Open-top cavity check: point near top center should be outside
        top_z = bb.zmax
        mid_x, mid_y = bbox_center[0], bbox_center[1]
        assert not solid.isInside((mid_x, mid_y, top_z - 1e-4), tolerance=1e-6), (
            "Expected open cavity at top center, but point is inside."
        )
    
        # Wall material check: pick a point halfway between outer and inner boundaries (robust vs fillets)
        # Using known half-widths in local centered coordinates, then shift by bbox center.
        # Outer half-extents:
        hx_o = outer_x / 2.0
        hy_o = outer_y / 2.0
        # Inner half-extents:
        hx_i = inner_x / 2.0
        hy_i = inner_y / 2.0
    
        # Choose a point in the ring on +X side, centered in Y between inner and outer
        x_local = (hx_o + hx_i) / 2.0
        y_local = 0.0
        z_local = - (base_z + wall_z) / 2.0 + base_z + wall_z / 2.0  # mid of wall portion in global after centering -> simplify below
    
        # Compute a robust z: somewhere in the wall height above base top
        z_world = bb.zmin + base_z + wall_z / 2.0
    
        inside_wall_pt = (mid_x + x_local, mid_y + y_local, z_world)
        assert solid.isInside(inside_wall_pt, tolerance=1e-6), (
            f"Expected wall material at {inside_wall_pt}, but point is not inside."
        )
    
        # Fillet presence
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Expected fillet to create cylindrical faces (>=4), got {cyl_faces}"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998749/gpt_generated.stl')
