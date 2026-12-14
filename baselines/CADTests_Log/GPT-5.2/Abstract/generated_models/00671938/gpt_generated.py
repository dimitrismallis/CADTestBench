import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        r = 10.0
        offset_x = 12.0   # must be < 2r for overlap
        height = 20.0
        TOL = 1e-2
    
        # --- Step 1: Create 2D profile as combined face from two overlapping circle wires ---
        # Create two circle wires on the same workplane, then combine them into a single face.
        profile = (
            cq.Workplane("XY")
            .circle(r)                 # first circle wire at origin
            .center(offset_x, 0)       # move origin for second circle
            .circle(r)                 # second circle wire
            .combine()                 # boolean-combine wires into a single face (union)
        )
    
        # --- Debug: Step 1 ---
        # profile should contain a planar face now.
        bb1 = profile.val().BoundingBox()
        area1 = profile.val().Area()
        faces1 = profile.faces().size()
        edges1 = profile.edges().size()
    
        expected_xlen_2d = offset_x + 2 * r
        expected_ylen_2d = 2 * r
    
        print(f"[Step 1 - Combined 2D Face] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Combined 2D Face] Expected approx: x={expected_xlen_2d:.2f}, y={expected_ylen_2d:.2f}, z≈0")
        print(f"[Step 1 - Combined 2D Face] Area: {area1:.2f}")
        print(f"[Step 1 - Combined 2D Face] Faces(all): {faces1} (expected: 1 face on stack)")
        print(f"[Step 1 - Combined 2D Face] Edges(all): {edges1} (expected: >0, arcs)")
        pass_dim_2d = (abs(bb1.xlen - expected_xlen_2d) < 0.2) and (abs(bb1.ylen - expected_ylen_2d) < 0.2) and (bb1.zlen < 0.5)
        print(f"[Step 1 - Combined 2D Face] {'PASS' if pass_dim_2d else 'MISMATCH: 2D extents unexpected'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(height)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        solids2 = result.solids().size()
        planar_faces2 = result.faces("%Plane").size()
        cyl_faces2 = result.faces("%Cylinder").size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected approx: x={expected_xlen_2d:.2f}, y={expected_ylen_2d:.2f}, z={height:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.2f}")
        print(f"[Step 2 - Extrude] Solids: {solids2} (expected: 1)")
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces2} (expected: >=2)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces2} (expected: >=2)")
        pass_dim_3d = (abs(bb2.xlen - expected_xlen_2d) < 0.2) and (abs(bb2.ylen - expected_ylen_2d) < 0.2) and (abs(bb2.zlen - height) < TOL)
        print(f"[Step 2 - Extrude] {'PASS' if pass_dim_3d else 'MISMATCH: 3D extents unexpected'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.zlen - height) < TOL, f"Height: expected {height}, got {bb.zlen}"
        assert abs(bb.xlen - expected_xlen_2d) < 0.2, f"X extent: expected ~{expected_xlen_2d}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen_2d) < 0.2, f"Y extent: expected ~{expected_ylen_2d}, got {bb.ylen}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces from arc perimeter, got {cyl_faces}"
    
        # Volume check: union area of two equal circles * height
        d = offset_x
        assert d < 2 * r, f"Circles must overlap: offset_x={d} must be < 2r={2*r}"
        intersection_area = 2 * (r ** 2) * math.acos(d / (2 * r)) - (d / 2.0) * math.sqrt(max(0.0, 4 * r * r - d * d))
        union_area = 2 * math.pi * r * r - intersection_area
        expected_vol = union_area * height
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.4f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00671938/gpt_generated.stl')
