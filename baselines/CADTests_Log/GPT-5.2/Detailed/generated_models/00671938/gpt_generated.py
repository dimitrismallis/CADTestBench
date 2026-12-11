import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected_height=None):
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
        faces = wp.faces().size()
        solids = wp.solids().size()
    
        msg = f"[{tag}] BB (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}); " \
              f"min=({bb.xmin:.6f},{bb.ymin:.6f},{bb.zmin:.6f}) " \
              f"max=({bb.xmax:.6f},{bb.ymax:.6f},{bb.zmax:.6f}); " \
              f"Vol={vol:.9f}; Faces={faces}; Solids={solids}"
        print(msg)
    
        if expected_height is not None:
            ok_h = abs(bb.zlen - expected_height) < 1e-6
            print(f"[{tag}] Expected zlen={expected_height:.6f} -> {'PASS' if ok_h else 'MISMATCH'}")
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        height = 0.75
        diameter = 0.419231
        radius = diameter / 2.0
    
        c1 = (-0.09259, -0.022198, height / 2.0)
        c2 = (0.082574, 0.01872, height / 2.0)
    
        print(f"[Params] height={height}, diameter={diameter}, radius={radius}")
        print(f"[Params] center1={c1}, center2={c2}")
    
        # --- Step 1: First cylinder (sketch circle -> extrude) ---
        cyl1 = cq.Workplane("XY").circle(radius).extrude(height)
        # extrude makes z from 0..height by default; translate so center is at requested z=height/2 and x/y given
        cyl1 = cyl1.translate((c1[0], c1[1], c1[2] - height/2.0))
    
        # --- Debug: Step 1 ---
        _print_state("Step 1 - Cylinder 1", cyl1, expected_height=height)
        bb1 = cyl1.val().BoundingBox()
        exp_xlen = diameter
        exp_ylen = diameter
        ok_xy = abs(bb1.xlen - exp_xlen) < 1e-6 and abs(bb1.ylen - exp_ylen) < 1e-6
        ok_z = abs(bb1.zmin - 0.0) < 1e-6 and abs(bb1.zmax - height) < 1e-6
        print(f"[Step 1 - Cylinder 1] Expected xlen=ylen={diameter:.6f} -> {'PASS' if ok_xy else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder 1] Expected zmin=0, zmax={height:.6f} -> {'PASS' if ok_z else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder 1] Cylindrical faces={cyl1.faces('%Cylinder').size()} (expected: 1) -> "
              f"{'PASS' if cyl1.faces('%Cylinder').size()==1 else 'MISMATCH'}")
    
        # --- Step 2: Second cylinder (sketch circle -> extrude) ---
        cyl2 = cq.Workplane("XY").circle(radius).extrude(height)
        cyl2 = cyl2.translate((c2[0], c2[1], c2[2] - height/2.0))
    
        # --- Debug: Step 2 ---
        _print_state("Step 2 - Cylinder 2", cyl2, expected_height=height)
        bb2 = cyl2.val().BoundingBox()
        ok_xy2 = abs(bb2.xlen - exp_xlen) < 1e-6 and abs(bb2.ylen - exp_ylen) < 1e-6
        ok_z2 = abs(bb2.zmin - 0.0) < 1e-6 and abs(bb2.zmax - height) < 1e-6
        print(f"[Step 2 - Cylinder 2] Expected xlen=ylen={diameter:.6f} -> {'PASS' if ok_xy2 else 'MISMATCH'}")
        print(f"[Step 2 - Cylinder 2] Expected zmin=0, zmax={height:.6f} -> {'PASS' if ok_z2 else 'MISMATCH'}")
        print(f"[Step 2 - Cylinder 2] Cylindrical faces={cyl2.faces('%Cylinder').size()} (expected: 1) -> "
              f"{'PASS' if cyl2.faces('%Cylinder').size()==1 else 'MISMATCH'}")
    
        # --- Step 3: Union to make overlapping double-cylinder solid ---
        result = cyl1.union(cyl2)
    
        # --- Debug: Step 3 ---
        _print_state("Step 3 - Union", result, expected_height=height)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Union] Cylindrical faces={cyl_faces} (expected: 1 or 2 depending on overlap) -> "
              f"{'PASS' if cyl_faces in (1,2) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        shape = result.val()
        bb = shape.BoundingBox()
    
        # Basic Z placement: extruded height and located with midplane at z=height/2 => z spans [0, height]
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"zmax: expected {height}, got {bb.zmax}"
        assert abs(bb.zlen - height) < TOL, f"zlen: expected {height}, got {bb.zlen}"
    
        # Should be a single solid after union
        assert result.solids().size() == 1, f"solids: expected 1, got {result.solids().size()}"
    
        # Ensure both cylinder axes (centers along z midplane) lie inside final unioned body.
        # Using z=height/2 (the cylinder midplane) with small tolerance.
        assert shape.isInside((c1[0], c1[1], height/2.0), tolerance=1e-6), \
            "Center point of cylinder 1 expected inside final shape, but isInside returned False"
        assert shape.isInside((c2[0], c2[1], height/2.0), tolerance=1e-6), \
            "Center point of cylinder 2 expected inside final shape, but isInside returned False"
    
        # Volume should be <= sum of two separate cylinders and >= volume of one cylinder
        single_cyl_vol = math.pi * (radius**2) * height
        v = shape.Volume()
        assert v >= single_cyl_vol * (1 - 1e-6), f"volume: expected >= {single_cyl_vol}, got {v}"
        assert v <= 2 * single_cyl_vol * (1 + 1e-6), f"volume: expected <= {2*single_cyl_vol}, got {v}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00671938/gpt_generated.stl')
