import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        diameter = 0.374906
        height = 0.1875
    
        r = diameter / 2.0
        circle_center = (diameter / 2.0, diameter * 2.0 - 0.187124)
        poly_pts = [
            (0.0, 0.0),
            (0.0, diameter),
            ((diameter * 0.7) + 0.01883 - 0.0001, diameter),
        ]
    
        TOL = 1e-3
    
        # --- Step 1: Circle wire (debug/reference) ---
        circle_wp = cq.Workplane("XY").center(circle_center[0], circle_center[1]).circle(r)
    
        # --- Debug: Step 1 ---
        c_wire = circle_wp.val()
        c_bb = c_wire.BoundingBox()
        print(f"[Step 1 - Circle wire] BB: xlen={c_bb.xlen:.6f}, ylen={c_bb.ylen:.6f}, zlen={c_bb.zlen:.6f}")
        print(f"[Step 1 - Circle wire] Expected xlen=ylen~{diameter:.6f}")
        print(f"[Step 1 - Circle wire] PASS? {abs(c_bb.xlen - diameter) < 1e-3 and abs(c_bb.ylen - diameter) < 1e-3}")
    
        # --- Step 2: Polygon wire (debug/reference) ---
        poly_wp = cq.Workplane("XY").polyline(poly_pts).close()
    
        # --- Debug: Step 2 ---
        p_wire = poly_wp.val()
        p_bb = p_wire.BoundingBox()
        exp_poly_xlen = max(pt[0] for pt in poly_pts) - min(pt[0] for pt in poly_pts)
        exp_poly_ylen = max(pt[1] for pt in poly_pts) - min(pt[1] for pt in poly_pts)
        print(f"[Step 2 - Polygon wire] BB: xlen={p_bb.xlen:.6f}, ylen={p_bb.ylen:.6f}, zlen={p_bb.zlen:.6f}")
        print(f"[Step 2 - Polygon wire] Expected xlen~{exp_poly_xlen:.6f}, ylen~{exp_poly_ylen:.6f}")
        print(f"[Step 2 - Polygon wire] Edges: {poly_wp.edges().size()} (expected 3)")
        print(f"[Step 2 - Polygon wire] PASS? {poly_wp.edges().size()==3 and abs(p_bb.ylen-exp_poly_ylen)<1e-6}")
    
        # --- Step 3: Extrude circle and polygon separately into solids ---
        circle_solid = cq.Workplane("XY").center(circle_center[0], circle_center[1]).circle(r).extrude(height)
        poly_solid = cq.Workplane("XY").polyline(poly_pts).close().extrude(height)
    
        # --- Debug: Step 3 ---
        cs = circle_solid.val()
        ps = poly_solid.val()
        cs_bb = cs.BoundingBox()
        ps_bb = ps.BoundingBox()
        print(f"[Step 3 - Circle solid] BB: xlen={cs_bb.xlen:.6f}, ylen={cs_bb.ylen:.6f}, zlen={cs_bb.zlen:.6f}, vol={cs.Volume():.9f}")
        print(f"[Step 3 - Polygon solid] BB: xlen={ps_bb.xlen:.6f}, ylen={ps_bb.ylen:.6f}, zlen={ps_bb.zlen:.6f}, vol={ps.Volume():.9f}")
        print(f"[Step 3 - Circle solid] Cyl faces: {circle_solid.faces('%Cylinder').size()} (expected 1)")
        print(f"[Step 3 - Solids] PASS? {abs(cs_bb.zlen-height)<1e-6 and abs(ps_bb.zlen-height)<1e-6}")
    
        # --- Step 4: Union solids to form final heart solid ---
        solid = poly_solid.union(circle_solid)
    
        # --- Debug: Step 4 ---
        s_val = solid.val()
        s_bb = s_val.BoundingBox()
        print(f"[Step 4 - Union] solids count: {solid.solids().size()} (expected 1)")
        print(f"[Step 4 - Union] BB: xlen={s_bb.xlen:.6f}, ylen={s_bb.ylen:.6f}, zlen={s_bb.zlen:.6f}")
        print(f"[Step 4 - Union] Volume: {s_val.Volume():.9f} (expected > each individual vol)")
        print(f"[Step 4 - Union] Cylindrical faces: {solid.faces('%Cylinder').size()} (expected >= 1)")
        print(f"[Step 4 - Union] PASS? {solid.solids().size()==1 and abs(s_bb.zlen-height)<1e-6}")
    
        # --- Step 5: Translate to center vertically ---
        result = solid.translate((0, 0, -height / 2.0))
    
        # --- Debug: Step 5 ---
        r_val = result.val()
        r_bb = r_val.BoundingBox()
        print(f"[Step 5 - Z Center] BB zmin={r_bb.zmin:.6f}, zmax={r_bb.zmax:.6f}, zlen={r_bb.zlen:.6f}")
        print(f"[Step 5 - Z Center] Expected zmin=-{height/2.0:.6f}, zmax=+{height/2.0:.6f}")
        print(f"[Step 5 - Z Center] PASS? {abs((r_bb.zmin + r_bb.zmax)/2.0) < 1e-6}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin + height/2.0) < TOL, f"Z min: expected {-height/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - height/2.0) < TOL, f"Z max: expected {height/2.0}, got {bb.zmax}"
        assert final.Volume() > 0, f"Expected positive volume, got {final.Volume()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected >=1 cylindrical face from circle portion, got {cyl_faces}"
    
        assert result.faces(">Z").size() >= 1, f"Expected >=1 top face, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() >= 1, f"Expected >=1 bottom face, got {result.faces('<Z').size()}"
    
        # Rough XY scale checks (not assuming exact heart extents)
        assert bb.xlen >= diameter - 1e-3, f"X extent too small: expected >= {diameter}, got {bb.xlen}"
        assert bb.ylen >= diameter, f"Y extent too small: expected >= {diameter}, got {bb.ylen}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00857821/gpt_generated.stl')
