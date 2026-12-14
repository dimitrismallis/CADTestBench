import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (mm)
        # -------------------------
        semi_d = 40.0
        semi_r = semi_d / 2.0
        rect_w = semi_d
        rect_h = 30.0
        thickness = 6.0
    
        hole_d = semi_d / 4.0
        hole_r = hole_d / 2.0
    
        expected_x = semi_d
        expected_y = rect_h + semi_r
        expected_z = thickness
    
        # --- Step 1: Build tag body as union of two extrusions: rectangle prism + cylinder prism ---
        rect_prism = (
            cq.Workplane("XY")
            .center(0, rect_h / 2.0)
            .rect(rect_w, rect_h)
            .extrude(thickness)
        )
        cyl_prism = cq.Workplane("XY").circle(semi_r).extrude(thickness)
        tag = rect_prism.union(cyl_prism)
    
        # --- Debug: Step 1 ---
        s1 = tag.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        print(f"[Step 1 - Union body] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Union body] Expected: x≈{expected_x:.2f}, y≈{expected_y:.2f}, z≈{expected_z:.2f}")
        print(f"[Step 1 - Union body] Volume: {vol1:.2f} (should be > 0)")
        print(f"[Step 1 - Union body] Faces: {tag.faces().size()} (expected: >= 6)")
        print(
            f"[Step 1 - Union body] "
            f"{'PASS' if abs(bb1.xlen-expected_x) < 0.05 and abs(bb1.ylen-expected_y) < 0.05 and abs(bb1.zlen-expected_z) < 0.05 else 'MISMATCH: extents unexpected'}"
        )
    
        # --- Step 2: Cut circular through-hole at center of semicircle (0,0), through thickness ---
        tag_hole = tag.faces(">Z").workplane(centerOption="ProjectedOrigin").hole(hole_d)
    
        # --- Debug: Step 2 ---
        s2 = tag_hole.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cyl_faces = tag_hole.faces("%Cylinder").size()
        circ_edges = tag_hole.edges("%Circle").size()
        print(f"[Step 2 - Hole cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hole cut] Expected: x≈{expected_x:.2f}, y≈{expected_y:.2f}, z≈{expected_z:.2f}")
        print(f"[Step 2 - Hole cut] Volume: {vol2:.2f}")
        print(f"[Step 2 - Hole cut] Cylindrical faces: {cyl_faces} (expected: >=1)")
        print(f"[Step 2 - Hole cut] Circular edges: {circ_edges} (expected: >=2 for hole rims)")
        print(
            f"[Step 2 - Hole cut] "
            f"{'PASS' if abs(bb2.zlen-expected_z) < 0.05 and cyl_faces >= 1 and circ_edges >= 2 else 'MISMATCH: hole cut unexpected'}"
        )
    
        # --- Final object verification ---
        result = tag_hole
        solid = result.val()
        bb = solid.BoundingBox()
    
        TOL = 0.05
    
        # Extents
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X extent: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y extent: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z extent: expected {expected_z}, got {bb.zlen}"
    
        # Hole existence and indicators
        assert result.faces("%Cylinder").size() >= 1, (
            f"Cylindrical faces: expected >=1 for a through-hole, got {result.faces('%Cylinder').size()}"
        )
        assert result.edges("%Circle").size() >= 2, (
            f"Circular edges: expected >=2 for hole rims, got {result.edges('%Circle').size()}"
        )
    
        # Volume check:
        # Union area in XY:
        # rectangle area + circle area - overlap
        # With rect bottom at y=0 and height rect_h >= semi_r, rectangle contains the full upper half of circle.
        rect_area = rect_w * rect_h
        circle_area = math.pi * semi_r**2
        overlap_area = 0.5 * circle_area
        union_area = rect_area + circle_area - overlap_area  # = rect_area + 0.5*circle_area
    
        expected_vol = union_area * thickness - (math.pi * hole_r**2 * thickness)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Top/bottom faces should exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Symmetry about X axis
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00031303/gpt_generated.stl')
