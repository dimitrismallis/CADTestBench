import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        h = 0.6
        cyl_d = 1.498046
        cyl_r = cyl_d / 2.0
    
        hole_d = 0.748126
        hole_r = hole_d / 2.0
    
        chan_len = 0.188827                 # radial length outward
        chan_w = cyl_d / 2.0                # "width approximately equal to half the diameter"
        chan_depth = h                      # equals cylinder height
        pad = 0.142454                      # padding from cylinder edge (gap)
    
        TOL = 1e-3
    
        # --- Step 1: Base cylinder ---
        result = cq.Workplane("XY").cylinder(h, cyl_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = math.pi * (cyl_r ** 2) * h
        print("[Step 1 - Base cylinder]")
        print(f"  BoundingBox (x,y,z): ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected approx ({cyl_d:.6f}, {cyl_d:.6f}, {h:.6f})")
        print(f"  Volume: {s1.Volume():.6f} expected {exp_vol1:.6f}")
        print(f"  Faces: {result.faces().size()} (expected 3 for a simple cylinder)")
        print(f"  PASS/MISMATCH dims: {'PASS' if abs(bb1.xlen-cyl_d)<1e-6 and abs(bb1.ylen-cyl_d)<1e-6 and abs(bb1.zlen-h)<1e-6 else 'MISMATCH'}")
    
        # --- Step 2: Center through-hole ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        exp_hole_vol = math.pi * (hole_r ** 2) * h
        exp_vol2 = exp_vol1 - exp_hole_vol
        print("[Step 2 - Through hole]")
        print(f"  BoundingBox (x,y,z): ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected unchanged ({cyl_d:.6f}, {cyl_d:.6f}, {h:.6f})")
        print(f"  Volume: {s2.Volume():.6f} expected {exp_vol2:.6f}")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected >=2: outer + inner hole)")
        print(f"  PASS/MISMATCH bb: {'PASS' if abs(bb2.xlen-cyl_d)<1e-6 and abs(bb2.ylen-cyl_d)<1e-6 and abs(bb2.zlen-h)<1e-6 else 'MISMATCH'}")
    
        # --- Step 3: Add rectangular channel protrusion on +X, with padding gap from cylinder ---
        # Channel inner face at x = cyl_r + pad (so it does NOT touch cylinder).
        x_inner = cyl_r + pad
        x_outer = x_inner + chan_len
        x_center = (x_inner + x_outer) / 2.0
    
        channel = cq.Workplane("XY").box(chan_len, chan_w, chan_depth, centered=True).translate((x_center, 0, 0))
    
        # Use union: because of the gap, this will typically result in a Compound with 2 solids (not fused).
        result = result.union(channel)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        chan_vol = chan_len * chan_w * chan_depth
        exp_vol3 = exp_vol2 + chan_vol
        exp_xlen3 = x_outer - (-cyl_r)  # xmin ~ -cyl_r, xmax = x_outer
        print("[Step 3 - Channel union (padded, non-touching)]")
        print(f"  Channel placement: x_inner={x_inner:.6f}, x_outer={x_outer:.6f}, x_center={x_center:.6f}")
        print(f"  BoundingBox (x,y,z): ({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected approx (xlen={exp_xlen3:.6f}, ylen={cyl_d:.6f}, zlen={h:.6f})")
        print(f"  Volume: {s3.Volume():.6f} expected approx {exp_vol3:.6f} (no overlap; gap present)")
        print(f"  Solids in result: {result.solids().size()} (expected 2 due to padding gap)")
        print(f"  PASS/MISMATCH xlen: {'PASS' if abs(bb3.xlen-exp_xlen3) < 1e-6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        shape = result.val()
        bb = shape.BoundingBox()
    
        # Overall Z height
        assert abs(bb.zlen - h) < TOL, f"Z height: expected {h}, got {bb.zlen}"
    
        # Overall Y size should still be governed by the cylinder diameter (since chan_w=cyl_d/2 < cyl_d)
        assert abs(bb.ylen - cyl_d) < TOL, f"Y size: expected {cyl_d}, got {bb.ylen}"
    
        # X size extends cylinder (-cyl_r) to channel outer face (x_outer)
        exp_xlen = x_outer + cyl_r
        assert abs(bb.xlen - exp_xlen) < TOL, f"X size: expected {exp_xlen}, got {bb.xlen}"
    
        # Because of padding, channel is not fused: should be two solids in a compound.
        solid_count = result.solids().size()
        assert solid_count == 2, f"Solid count: expected 2 (cylinder + separate channel due to gap), got {solid_count}"
    
        # Hole existence: cylinder portion should contribute at least 2 cylindrical faces (outer + inner hole)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >=2 (outer + hole), got {cyl_faces}"
    
        # Volume check: sum of cylinder-with-hole volume + channel volume (no overlap due to gap)
        expected_total_vol = exp_vol3
        actual_vol = shape.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_total_vol}, got {actual_vol} (rel err {rel_err:.3%})"
    
        # Padding gap check: point in the gap region should be outside the compound
        gap_x = (cyl_r + x_inner) / 2.0
        assert not shape.isInside((gap_x, 0, 0), tolerance=1e-6), (
            f"Padding gap: expected point ({gap_x},0,0) to be outside (gap present), but it's inside."
        )
    
        # Channel presence: a point well inside the channel box should be inside the compound
        inside_chan_x = x_inner + chan_len * 0.75
        assert shape.isInside((inside_chan_x, 0, 0), tolerance=1e-6), (
            f"Channel: expected point ({inside_chan_x},0,0) to be inside channel/compound, but it's outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672309/gpt_generated.stl')
