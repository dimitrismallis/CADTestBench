import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _dbg(label: str, wp: cq.Workplane, expected_z=None):
        shape = wp.val()
        bb = shape.BoundingBox()
        print(f"[{label}] BB (x,y,z)=({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f}) "
              f"min=({bb.xmin:.3f},{bb.ymin:.3f},{bb.zmin:.3f}) max=({bb.xmax:.3f},{bb.ymax:.3f},{bb.zmax:.3f})")
        print(f"[{label}] Volume: {shape.Volume():.3f}")
        print(f"[{label}] Solids: {wp.solids().size()}, Faces: {wp.faces().size()}, Edges: {wp.edges().size()}")
        if expected_z is not None:
            ok = abs(bb.zlen - expected_z) < 1e-3
            print(f"[{label}] Expected Z thickness={expected_z:.3f}, actual={bb.zlen:.3f} -> {'PASS' if ok else 'MISMATCH'}")
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        H = 60.0          # overall height (Y)
        W = 40.0          # nominal width (X)
        T = 8.0           # stroke thickness
        Z = 10.0          # extrusion depth
    
        # Bowl (upper right) as an outer block with inner cutout
        bowl_outer_w = 26.0
        bowl_outer_h = 30.0
        bowl_inner_w = bowl_outer_w - 2 * T
        bowl_inner_h = bowl_outer_h - 2 * T
    
        # Diagonal leg
        leg_len = 34.0
        leg_w = T
        leg_angle_deg = -35.0
    
        # Helper: make an extruded rectangular prism by center point in XY, thickness in Z
        def prism(cx, cy, sx, sy):
            return cq.Workplane("XY").center(cx, cy).rect(sx, sy).extrude(Z)
    
        # --- Step 1: Main strokes (stem + top + mid) as 3D, unioned ---
        stem = prism(T/2, H/2, T, H)
        top = prism(W/2, H - T/2, W, T)
        mid = prism((W * 0.65)/2, H * 0.52, W * 0.65, T)
    
        r_solid = stem.union(top).union(mid)
    
        # --- Debug: Step 1 ---
        _dbg("Step 1 - Stem+Bars union", r_solid, expected_z=Z)
        print(f"[Step 1 - Stem+Bars union] Cylindrical faces: {r_solid.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 1 - Stem+Bars union] PASS/MISMATCH: "
              f"{'PASS' if r_solid.solids().size()==1 and abs(r_solid.val().BoundingBox().zlen-Z)<1e-3 else 'MISMATCH'}")
    
        # --- Step 2: Bowl outer block, then cut inner block (both extruded), then union to main ---
        bowl_outer = prism(T + bowl_outer_w/2, H - bowl_outer_h/2, bowl_outer_w, bowl_outer_h)
        bowl_inner = prism(T + bowl_outer_w/2, H - bowl_outer_h/2, bowl_inner_w, bowl_inner_h)
    
        bowl = bowl_outer.cut(bowl_inner)
        r_solid = r_solid.union(bowl)
    
        # --- Debug: Step 2 ---
        _dbg("Step 2 - Add bowl (cutout)", r_solid, expected_z=Z)
        print(f"[Step 2 - Add bowl] Cylindrical faces: {r_solid.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 2 - Add bowl] Planar faces: {r_solid.faces('%Plane').size()} (expected >= 6)")
        print(f"[Step 2 - Add bowl] PASS/MISMATCH: {'PASS' if r_solid.solids().size()==1 else 'MISMATCH'}")
    
        # --- Step 3: Diagonal leg as rotated extruded rectangle, union ---
        # Build at origin, extrude, then rotate about Z and translate into place to avoid 2D rotate quirks.
        leg = (
            cq.Workplane("XY")
            .rect(leg_len, leg_w)
            .extrude(Z)
            .rotate((0, 0, 0), (0, 0, 1), leg_angle_deg)
            .translate((T + 12.0, H * 0.33, 0))
        )
        r_solid = r_solid.union(leg)
    
        # --- Debug: Step 3 ---
        _dbg("Step 3 - Add diagonal leg", r_solid, expected_z=Z)
        bb3 = r_solid.val().BoundingBox()
        print(f"[Step 3 - Add diagonal leg] Envelope approx: xlen={bb3.xlen:.3f}, ylen={bb3.ylen:.3f}, zlen={bb3.zlen:.3f}")
        print(f"[Step 3 - Add diagonal leg] Cylindrical faces: {r_solid.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 3 - Add diagonal leg] PASS/MISMATCH: "
              f"{'PASS' if r_solid.solids().size()==1 and abs(bb3.zlen-Z)<1e-3 else 'MISMATCH'}")
    
        result = r_solid
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert solid.Volume() > 0, f"Expected positive volume, got {solid.Volume()}"
        assert abs(bb.zlen - Z) < TOL, f"Expected Z thickness {Z}, got {bb.zlen}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 6, f"Expected at least 6 planar faces, got {plane_faces}"
    
        # Sanity envelope: should be about H tall, and not wildly outside W
        assert bb.ylen >= H * 0.85, f"Expected Y extent >= {H*0.85}, got {bb.ylen}"
        assert bb.ylen <= H + 8.0, f"Expected Y extent <= {H+8.0}, got {bb.ylen}"
        assert bb.xlen >= W * 0.6, f"Expected X extent >= {W*0.6}, got {bb.xlen}"
        assert bb.xlen <= W + 20.0, f"Expected X extent <= {W+20.0}, got {bb.xlen}"
    
        # Point-inside checks to ensure key features exist
        assert solid.isInside((T/2, T/2, Z/2), tolerance=1e-6), \
            "Expected point inside left stem near bottom, but it was outside"
        assert solid.isInside((W*0.6, H - T/2, Z/2), tolerance=1e-6), \
            "Expected point inside top bar, but it was outside"
        # Should be hollow in the bowl center (inner cutout)
        hollow_pt = (T + bowl_outer_w/2, H - bowl_outer_h/2, Z/2)
        assert not solid.isInside(hollow_pt, tolerance=1e-6), \
            f"Expected bowl inner area to be hollow at {hollow_pt}, but it was inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520638/gpt_generated.stl')
