import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        rect_L = 60.0  # X direction
        rect_W = 54.0  # Y direction (shorter side)
        thickness = 2.0
    
        trap_base = (2.0 / 3.0) * rect_W  # bottom base length (along X)
        target_side = trap_base / 10.0
    
        trap_h = target_side / math.sqrt(2.0)  # side≈sqrt(2)*h to get ~45° base angle
        trap_inset = trap_h
        trap_top = trap_base - 2.0 * trap_inset
    
        if trap_top < 1.0:
            trap_top = 1.0
            trap_inset = (trap_base - trap_top) / 2.0
            trap_h = trap_inset
    
        x_offset = 3.0  # marginally to the right
    
        expected_y_span_2d = rect_W + trap_h
    
        # ---------------- Step 1: Rectangle sketch ----------------
        profile = cq.Workplane("XY").rect(rect_L, rect_W)
    
        # --- Debug: Step 1 ---
        s1 = profile.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Rectangle wire] BB (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected≈({rect_L:.2f},{rect_W:.2f},0.00)")
        print(f"[Step 1 - Rectangle wire] Edges: {profile.edges().size()} expected=4")
        print(f"[Step 1 - Rectangle wire] PASS? {('PASS' if abs(bb1.xlen-rect_L)<1e-6 and abs(bb1.ylen-rect_W)<1e-6 else 'MISMATCH')}")
    
        # ---------------- Step 2: Trapezoid sketch ----------------
        bx = trap_base / 2.0
        tx = trap_top / 2.0
    
        y0 = rect_W / 2.0
        y1 = y0 + trap_h
    
        trap_wire = (
            cq.Workplane("XY")
            .moveTo(x_offset - bx, y0)
            .lineTo(x_offset + bx, y0)
            .lineTo(x_offset + tx, y1)
            .lineTo(x_offset - tx, y1)
            .close()
        )
    
        # --- Debug: Step 2 ---
        s2 = trap_wire.val()
        bb2 = s2.BoundingBox()
        print(f"[Step 2 - Trapezoid wire] trap_base={trap_base:.2f}, trap_top={trap_top:.2f}, trap_h={trap_h:.2f}, target_side≈{target_side:.2f}")
        print(f"[Step 2 - Trapezoid wire] BB (x,y)=({bb2.xlen:.2f},{bb2.ylen:.2f}) expected≈({trap_base:.2f},{trap_h:.2f})")
        print(f"[Step 2 - Trapezoid wire] y-range=({bb2.ymin:.2f}..{bb2.ymax:.2f}) expected bottom≈{y0:.2f}, top≈{y1:.2f}")
        print(f"[Step 2 - Trapezoid wire] Edges: {trap_wire.edges().size()} expected=4")
        print(f"[Step 2 - Trapezoid wire] PASS? {('PASS' if abs(bb2.ylen-trap_h)<1e-6 and abs(bb2.ymin-y0)<1e-6 else 'MISMATCH')}")
    
        # ---------------- Step 3: Union as thin solids (helper) ----------------
        rect_thin = cq.Workplane("XY").add(profile.val()).toPending().extrude(0.1, combine=False)
        trap_thin = cq.Workplane("XY").add(trap_wire.val()).toPending().extrude(0.1, combine=False)
        union_thin = rect_thin.union(trap_thin)
    
        # --- Debug: Step 3 ---
        s3 = union_thin.val()
        bb3 = s3.BoundingBox()
        print(f"[Step 3 - Union thin] BB (x,y,z)=({bb3.xlen:.2f},{bb3.ylen:.2f},{bb3.zlen:.2f}) expected y≈{expected_y_span_2d:.2f}, z≈0.10")
        print(f"[Step 3 - Union thin] Volume={s3.Volume():.2f} (thin placeholder)")
        print(f"[Step 3 - Union thin] Faces={union_thin.faces().size()} (may be >6 depending on split)")
        print(f"[Step 3 - Union thin] PASS? {('PASS' if abs(bb3.zlen-0.1)<1e-6 and abs(bb3.ylen-expected_y_span_2d)<1e-6 else 'MISMATCH')}")
    
        # ---------------- Step 4: Extrude final thickness ----------------
        # Use the outer wire of the top face as the final profile
        outer_wire = union_thin.faces(">Z").wires().val()
        result = (
            cq.Workplane("XY")
            .add(outer_wire)
            .toPending()
            .extrude(thickness, combine=False)
        )
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        print(f"[Step 4 - Final extrude] BB (x,y,z)=({bb4.xlen:.2f},{bb4.ylen:.2f},{bb4.zlen:.2f}) expected z≈{thickness:.2f}")
        print(f"[Step 4 - Final extrude] Volume={s4.Volume():.2f}")
        print(f"[Step 4 - Final extrude] Faces={result.faces().size()} (planar={result.faces('%Plane').size()})")
        print(f"[Step 4 - Final extrude] PASS? {('PASS' if abs(bb4.zlen-thickness)<1e-6 else 'MISMATCH')}")
    
        # ---------------- Final object verification ----------------
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Thickness
        assert abs(bb.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bb.zlen}"
    
        # Y span: rectangle + trapezoid height
        assert abs(bb.ylen - (rect_W + trap_h)) < 0.05, f"Y span: expected {rect_W+trap_h}, got {bb.ylen}"
    
        # X span at least rectangle length
        assert bb.xlen >= rect_L - TOL, f"X span: expected >= {rect_L}, got {bb.xlen}"
    
        # Center-of-mass x should match area-weighted expectation (rectangle centered at 0, trapezoid centered at x_offset)
        rect_area = rect_L * rect_W
        trap_area = (trap_base + trap_top) * trap_h / 2.0
        expected_cx = (rect_area * 0.0 + trap_area * x_offset) / (rect_area + trap_area)
        actual_cx = solid.Center().x
        assert abs(actual_cx - expected_cx) < 0.02, f"Center X: expected ~{expected_cx:.4f}, got {actual_cx:.4f}"
    
        # Planar faces: should have at least top and bottom
        assert result.faces("%Plane").size() >= 2, f"Planar faces: expected >=2, got {result.faces('%Plane').size()}"
    
        # Volume check (approx from analytic areas)
        expected_vol = (rect_area + trap_area) * thickness
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670960/gpt_generated.stl')
