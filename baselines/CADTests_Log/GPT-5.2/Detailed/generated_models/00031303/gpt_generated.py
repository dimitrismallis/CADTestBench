import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        o = wp.val()
        bb = o.BoundingBox()
        return bb, o
    
    def make_profile_pending() -> cq.Workplane:
        # returns a Workplane with a CLOSED pending wire (ready for extrude)
        rect_x = 0.75
        rect_y = 0.75
        semi_r = 0.75 / 2.0
    
        xL, xR = -rect_x / 2.0, rect_x / 2.0
        y_top = rect_y / 2.0
        y_join = -rect_y / 2.0
        y_bot = y_join - semi_r
    
        return (
            cq.Workplane("XY")
            .moveTo(xL, y_top)
            .lineTo(xR, y_top)
            .lineTo(xR, y_join)
            .threePointArc((0.0, y_bot), (xL, y_join))
            .close()
        )
    
    def create_cad() -> cq.Workplane:
        rect_x = 0.75
        rect_y = 0.75
        semi_d = 0.75
        semi_r = semi_d / 2.0
        extrude_h = 0.16071
    
        hole_d = 0.267857
        hole_r = hole_d / 2.0
    
        y_join = -rect_y / 2.0
    
        expected_x = rect_x
        expected_y = rect_y + semi_r
    
        # --- Step 1: Profile debug (thin extrude from fresh pending profile) ---
        profile_thin = make_profile_pending().extrude(0.001)
    
        # --- Debug: Step 1 ---
        bb, obj = _bb_info(profile_thin)
        print(f"[Step 1 - 2D profile as thin solid] BB xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[Step 1 - 2D profile as thin solid] Expected xlen={expected_x:.6f}, ylen={expected_y:.6f}, zlen~0.001000")
        print(f"[Step 1 - 2D profile as thin solid] Volume={obj.Volume():.9f}")
        print(f"[Step 1 - 2D profile as thin solid] Faces={profile_thin.faces().size()}, Edges={profile_thin.edges().size()}")
        ok1 = (abs(bb.xlen - expected_x) < 1e-4) and (abs(bb.ylen - expected_y) < 1e-4)
        print(f"[Step 1 - 2D profile as thin solid] {'PASS' if ok1 else 'MISMATCH: profile extents'}")
    
        # --- Step 2: Extrude final solid (extrude immediately from fresh pending profile) ---
        result = make_profile_pending().extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb, obj = _bb_info(result)
        print(f"[Step 2 - Extrude] BB xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected xlen={expected_x:.6f}, ylen={expected_y:.6f}, zlen={extrude_h:.6f}")
        print(f"[Step 2 - Extrude] Volume={obj.Volume():.9f}")
        print(f"[Step 2 - Extrude] Faces={result.faces().size()}, CylFaces={result.faces('%Cylinder').size()} (expect 0)")
        ok2 = (abs(bb.zlen - extrude_h) < 1e-5) and (abs(bb.xlen - expected_x) < 1e-4) and (abs(bb.ylen - expected_y) < 1e-4)
        print(f"[Step 2 - Extrude] {'PASS' if ok2 else 'MISMATCH: extrude dimensions'}")
    
        # --- Step 3: Cut the hole at center of semicircle ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0.0, y_join)
            .hole(hole_d, depth=extrude_h)
        )
    
        # --- Debug: Step 3 ---
        bb, obj = _bb_info(result)
        print(f"[Step 3 - Hole cut] BB xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[Step 3 - Hole cut] Volume={obj.Volume():.9f}")
        print(f"[Step 3 - Hole cut] CylFaces={result.faces('%Cylinder').size()} (expect 1)")
        print(f"[Step 3 - Hole cut] Circular edges={result.edges('%Circle').size()} (expect >=2)")
        ok3 = (result.faces("%Cylinder").size() == 1)
        print(f"[Step 3 - Hole cut] {'PASS' if ok3 else 'MISMATCH: hole creation'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb, obj = _bb_info(result)
    
        assert abs(bb.xlen - expected_x) < TOL, f"X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < 1e-5, f"Z height: expected {extrude_h}, got {bb.zlen}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        circ_edges = result.edges("%Circle").size()
        assert circ_edges >= 2, f"Circular edges: expected >=2, got {circ_edges}"
    
        base_area = (rect_x * rect_y) + (math.pi * semi_r**2) / 2.0
        hole_area = math.pi * hole_r**2
        expected_vol = (base_area - hole_area) * extrude_h
        actual_vol = obj.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.3%})"
    
        com = cq.Shape.centerOfMass(obj)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00031303/gpt_generated.stl')
