import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        side = 40.0
        corner_r = 6.0
        height = 12.0
        thin = 0.5  # temporary thickness for reliable face/solid inspection
        TOL = 1e-2
    
        area_expected = side * side - (4.0 - math.pi) * (corner_r ** 2)
        vol_expected = area_expected * height
    
        # --- Step 1: Build rounded-square sketch ---
        sk = cq.Sketch().rect(side, side).vertices().fillet(corner_r)
    
        # Create a thin solid from the sketch for robust inspection (avoid stack returning Vector/Sketch)
        probe = cq.Workplane("XY").placeSketch(sk).extrude(thin)
    
        # --- Debug: Step 1 ---
        probe_solid = probe.val()
        bb1 = probe_solid.BoundingBox()
        vol1 = probe_solid.Volume()
        vol1_expected = area_expected * thin
        print(f"[Step 1 - Probe thin solid] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected ~{side:.2f} x {side:.2f} x {thin:.2f})")
        print(f"[Step 1 - Probe thin solid] Volume: {vol1:.2f} (expected ~{vol1_expected:.2f})")
        print(f"[Step 1 - Probe thin solid] Faces: {probe.faces().size()} (expected: 6)")
        print(f"[Step 1 - Probe thin solid] Planar faces: {probe.faces('%Plane').size()} (expected: 2)")
        ok1 = (abs(bb1.xlen-side) < TOL and abs(bb1.ylen-side) < TOL and abs(bb1.zlen-thin) < TOL)
        print(f"[Step 1 - Probe thin solid] PASS/MISMATCH: {'PASS' if ok1 else 'MISMATCH'}")
    
        # --- Step 2: Build final extruded rounded square solid ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(height)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        print(f"[Step 2 - Final solid] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected ~{side:.2f} x {side:.2f} x {height:.2f})")
        print(f"[Step 2 - Final solid] Volume: {vol2:.2f} (expected ~{vol_expected:.2f})")
        print(f"[Step 2 - Final solid] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Final solid] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Final solid] Side faces (#Z): {result.faces('#Z').size()} (expected: 4)")
        ok2 = (abs(bb2.xlen-side) < TOL and abs(bb2.ylen-side) < TOL and abs(bb2.zlen-height) < TOL)
        print(f"[Step 2 - Final solid] PASS/MISMATCH: {'PASS' if ok2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result
        s = final.val()
        bb = s.BoundingBox()
    
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        assert abs(bb.xlen - side) < TOL, f"Overall X size: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y size: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # Extrude should go from z=0 to z=height; x/y symmetric about origin
        assert abs(bb.xmin + side / 2) < TOL and abs(bb.xmax - side / 2) < TOL, (
            f"X extents: expected [{-side/2}, {side/2}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + side / 2) < TOL and abs(bb.ymax - side / 2) < TOL, (
            f"Y extents: expected [{-side/2}, {side/2}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - height) < TOL, (
            f"Z extents: expected [0, {height}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        rel_err = abs(s.Volume() - vol_expected) / vol_expected
        assert rel_err < 0.02, f"Volume: expected ~{vol_expected}, got {s.Volume()} (rel err {rel_err:.4f})"
    
        assert final.faces().size() == 6, f"Faces: expected 6, got {final.faces().size()}"
        assert final.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {final.faces('%Plane').size()}"
        assert final.faces("#Z").size() == 4, f"Side faces (#Z): expected 4, got {final.faces('#Z').size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521969/gpt_generated.stl')
