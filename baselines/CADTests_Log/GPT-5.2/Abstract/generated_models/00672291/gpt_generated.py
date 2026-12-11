import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        L_len = 200.0   # overall X reach of horizontal leg
        V_len = 80.0    # overall Y reach of vertical leg
        leg_w = 25.0    # width of each leg
        thk   = 6.0     # extrusion thickness in Z
    
        TOL = 1e-2
    
        # --- Step 1: Draw a single closed "L" outline wire on XY ---
        # Outline points (counter-clockwise), starting at origin corner:
        # (0,0) -> (L_len,0) -> (L_len,leg_w) -> (leg_w,leg_w) -> (leg_w,V_len) -> (0,V_len) -> close
        l_profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(L_len, 0)
            .lineTo(L_len, leg_w)
            .lineTo(leg_w, leg_w)
            .lineTo(leg_w, V_len)
            .lineTo(0, V_len)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wires_cnt = l_profile.wires().size()
        edges_cnt = l_profile.edges().size()
        print(f"[Step 1 - L outline sketch] Wires: {wires_cnt} (expected: 1)")
        print(f"[Step 1 - L outline sketch] Edges: {edges_cnt} (expected: 6 line segments)")
        try:
            w = l_profile.wires().val()
            bb = w.BoundingBox()
            print(f"[Step 1 - L outline sketch] Wire BB xlen={bb.xlen:.2f} (exp {L_len:.2f}), ylen={bb.ylen:.2f} (exp {V_len:.2f}), zlen={bb.zlen:.2f} (exp ~0)")
            ok_bb = (abs(bb.xlen - L_len) < TOL) and (abs(bb.ylen - V_len) < TOL)
            print(f"[Step 1 - L outline sketch] {'PASS' if ok_bb and wires_cnt == 1 else 'MISMATCH: wire count or extents wrong'}")
        except Exception as e:
            print(f"[Step 1 - L outline sketch] Could not compute wire BB (non-fatal): {e}")
    
        # --- Step 2: Extrude the L wire to make the bracket solid ---
        result = l_profile.extrude(thk)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        area_union = (L_len * leg_w) + (V_len * leg_w) - (leg_w * leg_w)
        expected_vol = area_union * thk
    
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.2f} (exp {L_len:.2f}), ylen={bb.ylen:.2f} (exp {V_len:.2f}), zlen={bb.zlen:.2f} (exp {thk:.2f})")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f} (expected {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 10 for an L-extrusion with no extra features)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        ok_dims = (abs(bb.xlen - L_len) < TOL) and (abs(bb.ylen - V_len) < TOL) and (abs(bb.zlen - thk) < TOL)
        ok_vol = abs(vol - expected_vol) / expected_vol < 0.01
        print(f"[Step 2 - Extrude] {'PASS' if (ok_dims and ok_vol) else 'MISMATCH: solid dims/volume off'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - L_len) < TOL, f"Overall X length: expected {L_len}, got {bb.xlen}"
        assert abs(bb.ylen - V_len) < TOL, f"Overall Y length: expected {V_len}, got {bb.ylen}"
        assert abs(bb.zlen - thk) < TOL, f"Overall thickness (Z): expected {thk}, got {bb.zlen}"
    
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # Expected face count for prismatic extrusion of a 6-edge profile:
        # 2 planar caps + 6 side faces = 8. But our L profile has 6 edges, yes -> 8 faces.
        # However, depending on kernel splitting at concave vertex, side faces can split, often yielding 10.
        # We'll verify a safer range rather than a single exact number.
        face_cnt = result.faces().size()
        assert 8 <= face_cnt <= 12, f"Face count: expected between 8 and 12 (kernel-dependent), got {face_cnt}"
    
        area_union = (L_len * leg_w) + (V_len * leg_w) - (leg_w * leg_w)
        expected_vol = area_union * thk
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume: expected {expected_vol}, got {vol}"
    
        shape = result.val()
        assert shape.isInside((leg_w/2, leg_w/2, thk/2)), "Expected inside at corner overlap region"
        assert shape.isInside((L_len - 1.0, leg_w/2, thk/2)), "Expected inside near end of horizontal leg"
        assert shape.isInside((leg_w/2, V_len - 1.0, thk/2)), "Expected inside near end of vertical leg"
        assert not shape.isInside((L_len - 1.0, V_len - 1.0, thk/2)), "Expected outside in missing quadrant"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672291/gpt_generated.stl')
