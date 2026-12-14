import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.5
        W = 0.5
        H = 0.633333
    
        cyl_h = 0.116667
        cyl_d = 0.316667
        cyl_r = cyl_d / 2.0
    
        cav_L = 0.411666
        cav_W = 0.411666
        cav_depth = 0.533333  # informational; request conflicts with recess requirement
        recess_from_bottom = 0.05  # cavity bottom is 0.05 above outer bottom
    
        # Derived depth to satisfy recess requirement
        cut_depth = H - recess_from_bottom  # 0.583333
    
        # --- Step 1: Base rectangular block (centered on origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_vol = L * W * H
        print("[Step 1 - Base block]")
        print(f"  BoundingBox (x,y,z) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume = {vol:.9f} expected={exp_vol:.9f}")
        print(f"  Faces = {result.faces().size()} expected=6")
        print("  " + ("PASS" if (abs(bb.xlen-L)<1e-6 and abs(bb.ylen-W)<1e-6 and abs(bb.zlen-H)<1e-6) else "MISMATCH: base dimensions"))
    
        # --- Step 2: Add cylinder on top face, centered ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r).extrude(cyl_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        exp_vol = (L * W * H) + cyl_vol
        print("[Step 2 - Add top cylinder]")
        print(f"  BoundingBox (x,y,z) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) expected zlen~{H+cyl_h:.6f}")
        print(f"  Volume = {vol:.9f} expected~{exp_vol:.9f}")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} expected>=1")
        print("  " + ("PASS" if abs(bb.zlen-(H+cyl_h)) < 1e-6 else "MISMATCH: overall height after cylinder"))
    
        # --- Step 3: Cut bottom cavity using global-positioned cutter ---
        z_bottom = -H / 2.0
        cutter = (
            cq.Workplane("XY")
            .box(cav_L, cav_W, cut_depth, centered=(True, True, False))
            .translate((0, 0, z_bottom))
        )
        result = result.cut(cutter)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cav_vol = cav_L * cav_W * cut_depth
        exp_vol = (L * W * H) + cyl_vol - cav_vol
        print("[Step 3 - Cut bottom cavity (global cutter)]")
        print(f"  Requested cavity depth={cav_depth:.6f} but using cut_depth={cut_depth:.6f} to satisfy recess={recess_from_bottom:.6f}")
        print(f"  Cutter z-range expected: [{z_bottom:.6f}, {z_bottom+cut_depth:.6f}] (cavity bottom should end at z={z_bottom+cut_depth:.6f})")
        print(f"  BoundingBox (x,y,z) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) expected zlen~{H+cyl_h:.6f}")
        print(f"  Volume = {vol:.9f} expected~{exp_vol:.9f}")
        print("  " + ("PASS" if abs(vol-exp_vol)/exp_vol < 0.02 else "MISMATCH: cavity cut volume mismatch"))
    
        # --- Step 4: Translate so base of rectangle (outer bottom) lies on ground plane z=0 ---
        bb = result.val().BoundingBox()
        result = result.translate((0, 0, -bb.zmin))
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print("[Step 4 - Translate to ground]")
        print(f"  zmin after translate = {bb.zmin:.9f} expected=0.0")
        print(f"  BoundingBox (x,y,z) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H+cyl_h:.6f})")
        print(f"  Volume = {vol:.9f}")
        print("  " + ("PASS" if abs(bb.zmin) < 1e-9 else "MISMATCH: not on ground"))
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z height: expected {H+cyl_h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-8, f"Ground alignment: expected zmin 0, got {bb.zmin}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylinder boss: expected at least 1 cylindrical face, got {cyl_faces}"
    
        expected_vol = (L * W * H) + (math.pi * (cyl_r ** 2) * cyl_h) - (cav_L * cav_W * (H - recess_from_bottom))
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # Recess check with probes (after translation, outer bottom is z=0)
        solid = result.val()
    
        # Point near cavity center above cavity bottom should be in void => outside solid
        probe_void = (0.0, 0.0, recess_from_bottom + 0.01)
        assert not solid.isInside(probe_void, tolerance=1e-7), f"Cavity void probe expected outside solid at {probe_void}"
    
        # Point below cavity bottom but OUTSIDE cavity footprint should be in bottom wall => inside solid
        # Choose x just outside cavity half-length but still inside outer block.
        margin = 0.01
        x_outside_cavity = (cav_L / 2.0) + margin
        assert x_outside_cavity < (L / 2.0) - 1e-6, (
            f"Probe location invalid: x_outside_cavity={x_outside_cavity} not within block half-length {L/2.0}"
        )
        probe_wall = (x_outside_cavity, 0.0, recess_from_bottom - 0.01)
        assert solid.isInside(probe_wall, tolerance=1e-7), f"Bottom wall probe expected inside solid at {probe_wall}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520726/gpt_generated.stl')
