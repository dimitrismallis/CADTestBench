import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        side = 20.0          # square side length
        thickness = 2.0      # slightly extruded
        hole_d = 1.0         # very small center hole
        TOL = 1e-2
    
        # --- Step 1: Sketch square and extrude slightly (thin plate) ---
        result = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = side * side * thickness
        print(f"[Step 1 - Square plate] BoundingBox (x,y,z) = ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"[Step 1 - Square plate] Expected (x,y,z)     = ({side:.3f}, {side:.3f}, {thickness:.3f})")
        print(f"[Step 1 - Square plate] Volume = {vol1:.3f}, expected = {expected_vol1:.3f}")
        print(f"[Step 1 - Square plate] Faces total = {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Square plate] Planar faces = {result.faces('%Plane').size()} (expected: 6)")
        ok_step1 = (
            abs(bb1.xlen - side) < TOL and
            abs(bb1.ylen - side) < TOL and
            abs(bb1.zlen - thickness) < TOL and
            abs(vol1 - expected_vol1) / expected_vol1 < 1e-3
        )
        print(f"[Step 1 - Square plate] {'PASS' if ok_step1 else 'MISMATCH: plate dimensions/volume not as expected'}")
    
        # --- Step 2: Very small hole in the center (through hole) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        hole_vol = math.pi * (hole_d / 2.0) ** 2 * thickness
        expected_vol2 = expected_vol1 - hole_vol
    
        print(f"[Step 2 - Center hole] BoundingBox (x,y,z) = ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"[Step 2 - Center hole] Expected (x,y,z)     = ({side:.3f}, {side:.3f}, {thickness:.3f})")
        print(f"[Step 2 - Center hole] Volume = {vol2:.3f}, expected ~= {expected_vol2:.3f} (plate - hole)")
        print(f"[Step 2 - Center hole] Cylindrical faces = {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Center hole] Circular edges = {circ_edges} (expected: 2; top+bottom hole rims)")
    
        ok_step2 = (
            abs(bb2.xlen - side) < TOL and
            abs(bb2.ylen - side) < TOL and
            abs(bb2.zlen - thickness) < TOL and
            cyl_faces == 1 and
            circ_edges == 2
        )
        print(f"[Step 2 - Center hole] {'PASS' if ok_step2 else 'MISMATCH: hole edge/face counts not as expected'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions unchanged by hole
        assert abs(bb.xlen - side) < TOL, f"Overall X size: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y size: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall thickness: expected {thickness}, got {bb.zlen}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Hole presence: one cylindrical face for through-hole wall
        cyl_cnt = result.faces("%Cylinder").size()
        assert cyl_cnt == 1, f"Cylindrical face count: expected 1 (one hole wall), got {cyl_cnt}"
    
        # Hole rims: expect two circular edges (top and bottom)
        circ_cnt = result.edges("%Circle").size()
        assert circ_cnt == 2, f"Circular edge count: expected 2 (hole rims), got {circ_cnt}"
    
        # Centered hole: both circular edges should have centers at (0,0) in XY
        circle_edges = result.edges("%Circle").vals()
        for i, e in enumerate(circle_edges):
            c = e.CenterOfBoundBox()
            assert abs(c.x) < TOL and abs(c.y) < TOL, (
                f"Circle edge {i} center XY: expected (~0,~0), got ({c.x:.4f},{c.y:.4f})"
            )
    
        # Volume check (allow small tolerance due to kernel tolerances)
        expected_final_vol = side * side * thickness - (math.pi * (hole_d / 2.0) ** 2 * thickness)
        actual_final_vol = final_solid.Volume()
        rel_err = abs(actual_final_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_final_vol:.4f}, got {actual_final_vol:.4f} "
            f"(relative error {rel_err:.3%})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672804/gpt_generated.stl')
