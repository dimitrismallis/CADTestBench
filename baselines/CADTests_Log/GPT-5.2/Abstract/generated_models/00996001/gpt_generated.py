import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (mm)
        # -----------------------------
        outer_w = 60.0          # overall width (X)
        leg_h = 40.0            # upright height (Y below top)
        top_t = 6.0             # top thickness (Y)
        leg_t = 2.0 * top_t     # upright thickness (X) is twice top thickness
        depth = 20.0            # extrusion depth (Z)
    
        hole_d = 8.0            # small through-hole diameter
    
        outer_h = leg_h + top_t
        inner_w = outer_w - 2.0 * leg_t
    
        TOL = 1e-2
    
        # -----------------------------
        # Step 1: Create outer solid block
        # -----------------------------
        outer = cq.Workplane("XY").rect(outer_w, outer_h).extrude(depth)
    
        # --- Debug: Step 1 ---
        s1 = outer.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = outer_w * outer_h * depth
        print("[Step 1 - Outer block] BoundingBox: "
              f"x={bb1.xlen:.2f} (exp {outer_w:.2f}), y={bb1.ylen:.2f} (exp {outer_h:.2f}), z={bb1.zlen:.2f} (exp {depth:.2f})")
        print(f"[Step 1 - Outer block] Volume: {s1.Volume():.2f} (exp {expected_vol1:.2f})")
        print(f"[Step 1 - Outer block] Faces: {outer.faces().size()} (exp 6)")
        print(f"[Step 1 - Outer block] PASS? "
              f"{'PASS' if abs(bb1.xlen-outer_w)<TOL and abs(bb1.ylen-outer_h)<TOL and abs(bb1.zlen-depth)<TOL else 'MISMATCH'}")
    
        # -----------------------------
        # Step 2: Cut the interior opening (up to the underside of the top)
        # -----------------------------
        # Outer block spans Y from -outer_h/2 to +outer_h/2.
        # We want the interior void to span:
        #   bottom at y = -outer_h/2  (open bottom)
        #   top at y = +leg_h/2       (underside of top section)
        y_bottom = -outer_h / 2.0
        y_top = leg_h / 2.0
        cut_h = y_top - y_bottom  # = leg_h + top_t/2
        cut_center_y = (y_bottom + y_top) / 2.0  # = -top_t/4
    
        inner_cut = (
            cq.Workplane("XY")
            .box(inner_w, cut_h, depth, centered=True)
            .translate((0.0, cut_center_y, 0.0))
        )
    
        body = outer.cut(inner_cut)
    
        # --- Debug: Step 2 ---
        s2 = body.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 - (inner_w * cut_h * depth)
        print("[Step 2 - U cut] cut_h (Y): "
              f"{cut_h:.2f} (expected {leg_h + top_t/2.0:.2f}), cut_center_y: {cut_center_y:.2f} (expected {-top_t/4.0:.2f})")
        print("[Step 2 - U cut] BoundingBox (should match outer): "
              f"x={bb2.xlen:.2f} (exp {outer_w:.2f}), y={bb2.ylen:.2f} (exp {outer_h:.2f}), z={bb2.zlen:.2f} (exp {depth:.2f})")
        print(f"[Step 2 - U cut] Volume: {s2.Volume():.2f} (exp {expected_vol2:.2f})")
        print(f"[Step 2 - U cut] Faces: {body.faces().size()} (informational)")
        print(f"[Step 2 - U cut] PASS? "
              f"{'PASS' if abs(bb2.xlen-outer_w)<TOL and abs(bb2.ylen-outer_h)<TOL and abs(bb2.zlen-depth)<TOL else 'MISMATCH'}")
    
        # -----------------------------
        # Step 3: Cut centered through-hole
        # -----------------------------
        # Make a tool that certainly spans the full Z extent of the body.
        hole_tool = (
            cq.Workplane("XY")
            .circle(hole_d / 2.0)
            .extrude(depth * 3.0)              # long enough
            .translate((0.0, 0.0, -depth))     # shift so it covers below and above
        )
    
        result = body.cut(hole_tool)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        hole_vol = math.pi * (hole_d / 2.0) ** 2 * depth
        expected_vol3 = expected_vol2 - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 3 - Hole] BoundingBox (should be unchanged): "
              f"x={bb3.xlen:.2f} (exp {outer_w:.2f}), y={bb3.ylen:.2f} (exp {outer_h:.2f}), z={bb3.zlen:.2f} (exp {depth:.2f})")
        print(f"[Step 3 - Hole] Volume: {s3.Volume():.2f} (exp {expected_vol3:.2f})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (exp >= 1)")
        print(f"[Step 3 - Hole] PASS? "
              f"{'PASS' if abs(bb3.xlen-outer_w)<TOL and abs(bb3.ylen-outer_h)<TOL and abs(bb3.zlen-depth)<TOL and cyl_faces>=1 else 'MISMATCH'}")
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X length: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y length: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z length: expected {depth}, got {bb.zlen}"
    
        assert final.solids().size() == 1, f"Solids count: expected 1, got {final.solids().size()}"
    
        cyl_cnt = final.faces("%Cylinder").size()
        assert cyl_cnt >= 1, f"Cylindrical faces: expected >= 1 for a hole, got {cyl_cnt}"
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol3) / expected_vol3
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol3:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3%})"
    
        center_test_pt = (0.0, 0.0, depth / 2.0)
        assert not solid.isInside(center_test_pt, tolerance=1e-6), (
            f"Center point {center_test_pt} should be in the through-hole (void), but isInside() returned True"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00996001/gpt_generated.stl')
