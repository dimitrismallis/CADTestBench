import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_report(obj, label, exp=None):
        bb = obj.val().BoundingBox()
        vol = obj.val().Volume()
        faces = obj.faces().size()
        edges = obj.edges().size()
        cyl_faces = obj.faces("%Cylinder").size()
        plane_faces = obj.faces("%Plane").size()
        print(f"{label} BoundingBox (x,y,z) = ({bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f})")
        if exp:
            print(f"{label} Expected approx (x,y,z) = ({exp[0]:.2f}, {exp[1]:.2f}, {exp[2]:.2f})")
            ok = (abs(bb.xlen-exp[0]) < 1e-2) and (abs(bb.ylen-exp[1]) < 1e-2) and (abs(bb.zlen-exp[2]) < 1e-2)
            print(f"{label} {'PASS' if ok else 'MISMATCH: bbox dims differ'}")
        print(f"{label} Volume = {vol:.2f}")
        print(f"{label} Faces={faces}, Edges={edges}, PlanarFaces={plane_faces}, CylFaces={cyl_faces}")
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        top_w = 60.0
        top_l = 3.0 * top_w          # ≈ three times width
        top_t = top_w                # depth/thickness equal to width
    
        wall = 6.0                   # hollowing wall thickness
        leg_w = 18.0                 # leg width (in Y)
        leg_l = 3.0 * leg_w          # ≈ three times its width (in X)
        leg_h = 3.0 * leg_w          # vertical length also ≈ 3x leg width
    
        rod_d = 0.9 * leg_w          # marginally less than leg width
        rod_r = rod_d / 2.0
    
        leg_x_offset = (top_l / 2.0) - (leg_l / 2.0) - wall  # inset from the ends
        rod_z = -top_t/2.0 - leg_h + rod_r + 2.0             # near bottom of legs
    
        # ---------------- Step 1: Top solid (rectangular prism) ----------------
        result = cq.Workplane("XY").box(top_l, top_w, top_t, centered=True)
    
        # --- Debug: Step 1 ---
        _bb_report(result, "[Step 1 - Top solid]", exp=(top_l, top_w, top_t))
        print(f"[Step 1 - Top solid] Expected faces=6 -> {'PASS' if result.faces().size()==6 else 'MISMATCH'}")
    
        # ---------------- Step 2: Hollow underside ----------------
        inner_l = top_l - 2.0 * wall
        inner_w = top_w - 2.0 * wall
        inner_h = top_t - wall  # leaves top thickness=wall, opens bottom
        inner_center_z = (-top_t/2.0) + inner_h/2.0
    
        inner_cut = (
            cq.Workplane("XY")
            .box(inner_l, inner_w, inner_h, centered=True)
            .translate((0, 0, inner_center_z))
        )
        result = result.cut(inner_cut)
    
        # --- Debug: Step 2 ---
        _bb_report(result, "[Step 2 - Hollowed top]", exp=(top_l, top_w, top_t))
        print(f"[Step 2 - Hollowed top] CylFaces expected 0 -> {'PASS' if result.faces('%Cylinder').size()==0 else 'MISMATCH'}")
    
        # ---------------- Step 3: Add two legs ----------------
        leg = cq.Workplane("XY").box(leg_l, leg_w, leg_h, centered=True)
        leg_center_z = -top_t/2.0 - leg_h/2.0
    
        left_leg = leg.translate((-leg_x_offset, 0, leg_center_z))
        right_leg = leg.translate((leg_x_offset, 0, leg_center_z))
    
        result = result.union(left_leg).union(right_leg)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        exp_z = top_t + leg_h
        print(f"[Step 3 - Legs] BoundingBox (x,y,z)=({bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f})")
        print(f"[Step 3 - Legs] Expected overall zlen approx top_t+leg_h = {exp_z:.2f}")
        print(f"[Step 3 - Legs] {'PASS' if abs(bb3.zlen-exp_z)<1e-2 else 'MISMATCH: overall height wrong'}")
        print(f"[Step 3 - Legs] Volume = {result.val().Volume():.2f}")
        print(f"[Step 3 - Legs] CylFaces expected 0 -> {'PASS' if result.faces('%Cylinder').size()==0 else 'MISMATCH'}")
    
        # ---------------- Step 4: Add rod connecting legs ----------------
        span_between_leg_centers = 2.0 * leg_x_offset
        rod_len = span_between_leg_centers + leg_l * 0.8  # extend into legs
    
        # Build rod centered at origin, along X, then translate down to rod_z
        rod = (
            cq.Workplane("XY")
            .cylinder(rod_len, rod_r, direct=(1, 0, 0))
            .translate((0, 0, rod_z))
        )
    
        result = result.union(rod)
    
        # --- Debug: Step 4 ---
        _bb_report(result, "[Step 4 - Rod added]")
        bb4 = result.val().BoundingBox()
        print(f"[Step 4 - Rod added] Expected Y width stays ~top_w={top_w:.2f} -> "
              f"{'PASS' if abs(bb4.ylen-top_w)<1e-2 else 'MISMATCH'}")
        print(f"[Step 4 - Rod added] CylFaces expected >=1 -> {'PASS' if result.faces('%Cylinder').size()>=1 else 'MISMATCH'}")
    
        # ---------------- Final object verification ----------------
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - top_l) < 0.5, f"Overall X length: expected ~{top_l}, got {bb.xlen}"
        assert abs(bb.ylen - top_w) < TOL, f"Overall Y width: expected {top_w}, got {bb.ylen}"
        assert abs(bb.zlen - (top_t + leg_h)) < 0.5, f"Overall Z height: expected ~{top_t + leg_h}, got {bb.zlen}"
    
        # Rod presence
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face from rod, got {cyl_faces}"
    
        # Legs should extend below the top
        expected_zmin = -(top_t/2.0 + leg_h)
        assert abs(bb.zmin - expected_zmin) < 0.5, f"zmin: expected ~{expected_zmin}, got {bb.zmin}"
    
        # Hollow check via volume estimate (tolerant)
        full_top_vol = top_l * top_w * top_t
        inner_vol = inner_l * inner_w * inner_h
        expected_top_vol = full_top_vol - inner_vol
        legs_vol = 2.0 * (leg_l * leg_w * leg_h)
        rod_vol = math.pi * (rod_r ** 2) * rod_len
        expected_total_vol = expected_top_vol + legs_vol + rod_vol
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.08, f"Volume mismatch: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Symmetry about Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 0.5, f"Center of mass Y expected near 0 due to symmetry, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00851553/gpt_generated.stl')
