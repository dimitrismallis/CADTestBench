import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters (inches -> mm) ---
        inch = 25.4
    
        id_in = 0.70248     # inner diameter (in)
        od_in = 0.825       # outer diameter (in)
        pipe_h_in = 0.75    # pipe height (in)
        flange_t_in = 0.01125  # flange thickness (in)
    
        ID = id_in * inch
        OD = od_in * inch
        pipe_h = pipe_h_in * inch
        flange_t = flange_t_in * inch
    
        r_in = ID / 2.0
        r_out = OD / 2.0
        total_h = pipe_h + flange_t
    
        print("[Step 1 - Params] Units: mm")
        print(f"[Step 1 - Params] ID={ID:.5f} mm, OD={OD:.5f} mm")
        print(f"[Step 1 - Params] pipe_h={pipe_h:.5f} mm, flange_t={flange_t:.5f} mm, total_h={total_h:.5f} mm")
        print(f"[Step 1 - Params] {'PASS' if (OD>ID and pipe_h>0 and flange_t>0) else 'MISMATCH: invalid parameters'}")
    
        # --- Step 2: Main hollow pipe (annulus extrude), positioned above flange ---
        # Bottom of pipe starts at Z=flange_t, so overall bottom can be Z=0 after adding flange.
        pipe = (
            cq.Workplane("XY", origin=(0, 0, flange_t))
            .circle(r_out)
            .circle(r_in)
            .extrude(pipe_h)
        )
    
        # --- Debug: Step 2 ---
        pipe_solid = pipe.val()
        bb = pipe_solid.BoundingBox()
        expected_z = pipe_h
        expected_xy = OD
        print("[Step 2 - Pipe] BoundingBox (mm): "
              f"x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Pipe] Expected: x=y≈{expected_xy:.5f}, z≈{expected_z:.5f}")
        print(f"[Step 2 - Pipe] z-range: zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f} (expected zmin≈{flange_t:.5f}, zmax≈{(flange_t+pipe_h):.5f})")
        print(f"[Step 2 - Pipe] Volume: {pipe_solid.Volume():.5f}")
        print(f"[Step 2 - Pipe] Faces: {pipe.faces().size()}, CylFaces: {pipe.faces('%Cylinder').size()}")
        ok_dims = (abs(bb.xlen - expected_xy) < 1e-3 and abs(bb.zlen - expected_z) < 1e-3)
        print(f"[Step 2 - Pipe] {'PASS' if ok_dims else 'MISMATCH: pipe dimensions off'}")
    
        # --- Step 3: Thin flange at base (same annulus), union with pipe ---
        flange = (
            cq.Workplane("XY", origin=(0, 0, 0))
            .circle(r_out)
            .circle(r_in)
            .extrude(flange_t)
        )
    
        # Union: resulting solid should have total height = pipe_h + flange_t, OD unchanged, still hollow.
        result = pipe.union(flange)
    
        # --- Debug: Step 3 ---
        res_solid = result.val()
        bb = res_solid.BoundingBox()
        print("[Step 3 - Union flange] BoundingBox (mm): "
              f"x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 3 - Union flange] Expected: x=y≈{OD:.5f}, z≈{total_h:.5f}")
        print(f"[Step 3 - Union flange] z-range: zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f} (expected 0..{total_h:.5f})")
        print(f"[Step 3 - Union flange] Volume: {res_solid.Volume():.5f}")
        print(f"[Step 3 - Union flange] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 3 - Union flange] Faces: {result.faces().size()}, CylFaces: {result.faces('%Cylinder').size()}")
        ok_dims = (abs(bb.xlen - OD) < 1e-3 and abs(bb.zlen - total_h) < 1e-3 and abs(bb.zmin - 0.0) < 1e-6)
        print(f"[Step 3 - Union flange] {'PASS' if ok_dims else 'MISMATCH: final dimensions off'}")
    
        # --- Final object verification ---
        TOL = 1e-3  # mm-level tolerance for bounding box checks
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - OD) < TOL, f"Overall OD via bbox.xlen: expected {OD} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - OD) < TOL, f"Overall OD via bbox.ylen: expected {OD} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - total_h) < TOL, f"Overall height: expected {total_h} mm, got {bb.zlen} mm"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Bottom at Z=0: expected zmin 0.0, got {bb.zmin}"
        assert abs(bb.zmax - total_h) < TOL, f"Top at total_h: expected zmax {total_h}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid after union, got {result.solids().size()}"
    
        # Hollow check: should have inner and outer cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces (inner+outer), got {cyl_faces}"
    
        # Volume check: annulus volume for (pipe_h + flange_t) since flange is same annulus added at base
        expected_vol = math.pi * (r_out**2 - r_in**2) * total_h
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, (
            f"Volume mismatch: expected ~{expected_vol} mm^3, got {actual_vol} mm^3 "
            f"(rel err {rel_err:.4f})"
        )
    
        # Sanity: center should be on axis (x,y ~ 0). z should be around mid-height.
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center not on Z axis: got Center=({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00039012/gpt_generated.stl')
