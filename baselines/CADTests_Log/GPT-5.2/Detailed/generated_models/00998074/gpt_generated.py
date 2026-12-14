import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (units as given)
        # -----------------------------
        circle_d = 0.358436
        circle_r = circle_d / 2.0
    
        rect_len = 0.192347          # stem thickness in X
        rect_w = 0.592709
        rect_h = 7.0 * rect_w        # stem height in Y
        overlap = 0.02193            # overlap into circle (along Y)
    
        hole_d = 0.052367
        hole_offset_from_top_edge = 0.048552
    
        extrude_depth = 0.029536
    
        TOL = 2e-3
    
        # Derived placement
        rect_bottom_y = circle_r - overlap
        rect_center_y = rect_bottom_y + rect_h / 2.0
        rect_top_y = rect_bottom_y + rect_h
    
        expected_xlen = max(circle_d, rect_len)
        expected_ylen = rect_top_y - (-circle_r)
    
        # -----------------------------
        # Step 1: Build 2D pending wires robustly (circle + rectangle)
        # Use pushPoints so we don't lose the pending wire stack.
        # -----------------------------
        profile = (
            cq.Workplane("XY")
            .circle(circle_r)
            .pushPoints([(0.0, rect_center_y)])
            .rect(rect_len, rect_h)
        )
    
        # --- Debug: Step 1 ---
        wcnt1 = profile.wires().size()
        ecnt1 = profile.edges().size()
        fcnt1 = profile.faces().size()
        print(f"[Step 1 - 2D wires] wires={wcnt1} (expect 2), edges={ecnt1}, faces={fcnt1} (expect 0)")
        if wcnt1 > 0:
            # show overall bbox using all edges (more robust than picking one wire)
            bb1 = profile.edges().val().BoundingBox()
            print(f"[Step 1 - 2D wires] Edge BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
            print(f"[Step 1 - 2D wires] Expected approx xlen={expected_xlen:.6f}, ylen={expected_ylen:.6f}, z~0")
            print(f"[Step 1 - 2D wires] {'PASS' if abs(bb1.xlen-expected_xlen)<TOL and abs(bb1.ylen-expected_ylen)<TOL else 'MISMATCH: 2D bbox not as expected'}")
        else:
            print("[Step 1 - 2D wires] MISMATCH: no wires created")
    
        # -----------------------------
        # Step 2: Combine into single region (2D)
        # -----------------------------
        combined = profile.combine()
    
        # --- Debug: Step 2 ---
        wcnt2 = combined.wires().size()
        print(f"[Step 2 - Combined 2D] wires={wcnt2} (expect >=1)")
        if combined.edges().size() > 0:
            bb2 = combined.edges().val().BoundingBox()
            print(f"[Step 2 - Combined 2D] Edge BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
            print(f"[Step 2 - Combined 2D] {'PASS' if abs(bb2.xlen-expected_xlen)<TOL and abs(bb2.ylen-expected_ylen)<TOL else 'MISMATCH: combined bbox not as expected'}")
        else:
            print("[Step 2 - Combined 2D] MISMATCH: no edges after combine")
    
        # -----------------------------
        # Step 3: Extrude to 3D solid
        # -----------------------------
        solid = combined.extrude(extrude_depth)
    
        # --- Debug: Step 3 ---
        bb3 = solid.val().BoundingBox()
        s_cnt = solid.solids().size()
        print(f"[Step 3 - Extrude] solids={s_cnt} (expected 1)")
        print(f"[Step 3 - Extrude] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f} (expected z={extrude_depth:.6f})")
        print(f"[Step 3 - Extrude] Volume: {solid.val().Volume():.9f}")
        print(f"[Step 3 - Extrude] Faces: {solid.faces().size()} (expect >=6)")
        print(f"[Step 3 - Extrude] {'PASS' if s_cnt==1 and abs(bb3.zlen-extrude_depth)<1e-6 else 'MISMATCH: extrusion issue'}")
    
        # -----------------------------
        # Step 4: Cut hole near top edge of rectangle
        # -----------------------------
        hole_center_y = rect_top_y - hole_offset_from_top_edge
        result = (
            solid
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0.0, hole_center_y)
            .hole(hole_d)
        )
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        print(f"[Step 4 - Hole] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Hole] Volume: {result.val().Volume():.9f}")
        print(f"[Step 4 - Hole] Cylindrical faces: {cyl_faces} (expected >=1)")
        print(f"[Step 4 - Hole] Circular edges: {circ_edges} (expected >=2)")
        print(f"[Step 4 - Hole] {'PASS' if cyl_faces>=1 and result.val().Volume()<solid.val().Volume() else 'MISMATCH: hole not created'}")
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        final = result.val()
        bb = final.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.zlen - extrude_depth) < 1e-6, f"Extrude depth: expected {extrude_depth}, got {bb.zlen}"
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"X length: expected ~{expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Y length: expected ~{expected_ylen}, got {bb.ylen}"
    
        cyl_cnt = result.faces("%Cylinder").size()
        assert cyl_cnt >= 1, f"Expected cylindrical face(s) from hole, got {cyl_cnt}"
    
        circ_cnt = result.edges("%Circle").size()
        assert circ_cnt >= 2, f"Expected >=2 circular edges for thru-hole rims, got {circ_cnt}"
    
        assert final.Volume() > 0, f"Volume should be positive, got {final.Volume()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998074/gpt_generated.stl')
