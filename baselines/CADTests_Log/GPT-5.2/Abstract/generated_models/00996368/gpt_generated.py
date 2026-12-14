import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 90.0   # rectangle length along X
        W = 40.0   # rectangle width along Y
    
        semi_len = (2.0 / 3.0) * L   # semi-hex length along rectangle long edge
        protrude = 18.0              # protrusion in +Y from rectangle top edge
        chamfer_x = 10.0             # end chamfer run along X
    
        H = 12.0                     # final extrusion height
    
        TOL = 1e-2
    
        # --- Step 1: Rectangle sketch (as Sketch geometry) ---
        rect_sk = cq.Sketch().rect(L, W, mode="a")
    
        # --- Debug: Step 1 ---
        rect_tmp = cq.Workplane("XY").placeSketch(rect_sk).extrude(1.0)
        bb = rect_tmp.val().BoundingBox()
        print(f"[Step 1 - Rectangle sketch] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected {L:.2f}, {W:.2f}, 1.00)")
        print(f"[Step 1 - Rectangle sketch] Volume: {rect_tmp.val().Volume():.2f} (expected {L*W*1.0:.2f})")
        print(f"[Step 1 - Rectangle sketch] Faces: {rect_tmp.faces().size()} (expected 6)")
        print(f"[Step 1 - Rectangle sketch] PASS/MISMATCH: {'PASS' if abs(bb.xlen-L)<TOL and abs(bb.ylen-W)<TOL else 'MISMATCH'}")
    
        # --- Step 2: Build combined sketch in ONE Sketch object (rectangle + semi-hex polygon) ---
        x0 = -L / 2.0
        x1 = x0 + semi_len
    
        # Semi-hex polygon with longest edge p0->p1 on rectangle top edge (y=+W/2),
        # starting at rectangle left end (x=-L/2) and spanning semi_len.
        p0 = (x0, W/2.0)
        p1 = (x1, W/2.0)
        p2 = (x1, W/2.0 + protrude * 0.55)
        p3 = (x1 - chamfer_x, W/2.0 + protrude)
        p4 = (x0 + chamfer_x, W/2.0 + protrude)
        p5 = (x0, W/2.0 + protrude * 0.55)
    
        combo_sk = (
            cq.Sketch()
            .rect(L, W, mode="a")
            .polygon([p0, p1, p2, p3, p4, p5], mode="a")
            .assemble()
        )
    
        # --- Debug: Step 2 ---
        combo_tmp = cq.Workplane("XY").placeSketch(combo_sk).extrude(1.0)
        bb = combo_tmp.val().BoundingBox()
        expected_x = L
        expected_y = W + protrude
        print(f"[Step 2 - Combined sketch] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Combined sketch] Expected approx: x={expected_x:.2f}, y={expected_y:.2f}, z=1.00")
        print(f"[Step 2 - Combined sketch] Volume: {combo_tmp.val().Volume():.2f}")
        print(f"[Step 2 - Combined sketch] Solids: {combo_tmp.solids().size()} (expected 1)")
        print(f"[Step 2 - Combined sketch] PASS/MISMATCH: {'PASS' if abs(bb.xlen-expected_x)<0.2 and abs(bb.ylen-expected_y)<0.2 and combo_tmp.solids().size()==1 else 'MISMATCH'}")
    
        # --- Step 3: Extrude final solid from combined sketch ---
        result = cq.Workplane("XY").placeSketch(combo_sk).extrude(H)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Final extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected ~{expected_x:.2f}, ~{expected_y:.2f}, {H:.2f})")
        print(f"[Step 3 - Final extrude] Volume: {result.val().Volume():.2f}")
        print(f"[Step 3 - Final extrude] Faces total: {result.faces().size()}")
        print(f"[Step 3 - Final extrude] Top faces (>Z): {result.faces('>Z').size()} (expected 1)")
        print(f"[Step 3 - Final extrude] Bottom faces (<Z): {result.faces('<Z').size()} (expected 1)")
        print(f"[Step 3 - Final extrude] PASS/MISMATCH: {'PASS' if abs(bb.xlen-expected_x)<0.2 and abs(bb.ylen-expected_y)<0.2 and abs(bb.zlen-H)<TOL else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - expected_x) < 0.25, f"Overall X length: expected ~{expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 0.25, f"Overall Y length: expected ~{expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Extents: semi-hex starts at left end, but should not exceed rectangle ends in X
        assert abs(bb.xmin - (-L/2.0)) < 0.25, f"xmin: expected ~{-L/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - ( L/2.0)) < 0.25, f"xmax: expected ~{ L/2.0}, got {bb.xmax}"
    
        # Protrusion only to +Y
        assert abs(bb.ymin - (-W/2.0)) < 0.25, f"ymin: expected ~{-W/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - (W/2.0 + protrude)) < 0.25, f"ymax: expected ~{W/2.0 + protrude}, got {bb.ymax}"
    
        # Solid and top/bottom face sanity
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        # Semi-hex extent semantic check: point in protrusion just after start should be inside;
        # point in protrusion beyond x1 should be outside.
        solid = result.val()
        inside_test_pt = (x0 + 1.0, W/2.0 + 1.0, H/2.0)
        outside_test_pt = (x1 + 2.0, W/2.0 + protrude * 0.6, H/2.0)
        assert solid.isInside(inside_test_pt, tolerance=1e-6), f"Expected inside near semi-hex start, got False at {inside_test_pt}"
        assert not solid.isInside(outside_test_pt, tolerance=1e-6), f"Expected outside beyond semi-hex extent, got True at {outside_test_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00996368/gpt_generated.stl')
