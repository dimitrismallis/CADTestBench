import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-4
    
        # Parameters (units as given)
        L = 1.5
        W = 1.2
        H = 0.15
    
        big_d = 0.675
        small_d = 0.1968
    
        edge_offset = 0.033  # distance from rectangle edges to small-hole centers (along X)
    
        # Derived small-hole center x positions (box is centered at origin)
        x_left = -L / 2 + edge_offset
        x_right = L / 2 - edge_offset
    
        big_r = big_d / 2
        small_r = small_d / 2
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H
        print("[Step 1 - Base prism]")
        print(f"  BoundingBox (x,y,z): {bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected: {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"  Volume: {vol:.9f} | expected: {expected_vol:.9f}")
        print(f"  Faces: {result.faces().size()} | expected: 6")
        ok = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL and abs(vol - expected_vol) < 1e-9)
        print(f"  {'PASS' if ok else 'MISMATCH: base prism dimensions/volume not as expected'}")
    
        # Cutter height (taller than plate so boolean cut is guaranteed through)
        cutter_h = H * 3.0
    
        # --- Step 2: Cut central big hole using explicit cutter cylinder ---
        # Build cutter from XY: extrude upward then translate to be centered about z=0
        big_cutter = (
            cq.Workplane("XY")
            .circle(big_r)
            .extrude(cutter_h)
            .translate((0, 0, -cutter_h / 2))
        )
        result = result.cut(big_cutter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H - (math.pi * big_r * big_r * H)
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Central big hole (cutter cut)]")
        print(f"  BoundingBox (x,y,z): {bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected unchanged: {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"  Volume: {vol:.9f} | expected (minus 1 thru-hole): {expected_vol:.9f}")
        print(f"  Cylindrical faces: {cyl_faces} | expected: 1")
        ok = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL and abs(vol - expected_vol) / expected_vol < 1e-6 and cyl_faces == 1)
        print(f"  {'PASS' if ok else 'MISMATCH: big hole cut/volume mismatch'}")
    
        # --- Step 3: Cut two small holes using explicit cutter cylinders placed at x_left/x_right ---
        small_cutter = (
            cq.Workplane("XY")
            .pushPoints([(x_left, 0.0), (x_right, 0.0)])
            .circle(small_r)
            .extrude(cutter_h)
            .translate((0, 0, -cutter_h / 2))
        )
        result = result.cut(small_cutter)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H - (math.pi * big_r * big_r * H) - 2 * (math.pi * small_r * small_r * H)
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 3 - Two small holes (cutter cut)]")
        print(f"  Small hole x positions: left={x_left:.6f}, right={x_right:.6f} | expected: {-L/2+edge_offset:.6f}, {L/2-edge_offset:.6f}")
        print(f"  BoundingBox (x,y,z): {bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected unchanged: {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"  Volume: {vol:.9f} | expected (minus 3 thru-holes): {expected_vol:.9f}")
        print(f"  Cylindrical faces: {cyl_faces} | expected: 3")
        ok = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL and abs(vol - expected_vol) / expected_vol < 1e-6 and cyl_faces == 3)
        print(f"  {'PASS' if ok else 'MISMATCH: small holes cut/volume mismatch'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z) expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Cylindrical faces for 3 holes
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Expected 3 cylindrical faces (3 thru-holes), got {cyl_faces}"
    
        # Volume check (box - 3 full-thickness cylinders)
        expected_final_vol = L * W * H - (math.pi * big_r * big_r * H) - 2 * (math.pi * small_r * small_r * H)
        actual_final_vol = solid.Volume()
        rel_err = abs(actual_final_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 1e-6, f"Volume expected ~{expected_final_vol}, got {actual_final_vol} (rel err {rel_err})"
    
        # Points at hole centers should be void at mid-plane
        assert not solid.isInside((0.0, 0.0, 0.0), tolerance=1e-6), "Central hole point expected void but is inside"
        assert not solid.isInside((x_left, 0.0, 0.0), tolerance=1e-6), "Left small hole point expected void but is inside"
        assert not solid.isInside((x_right, 0.0, 0.0), tolerance=1e-6), "Right small hole point expected void but is inside"
    
        # Edge offset check for small holes
        left_dist = abs(x_left - bb.xmin)
        right_dist = abs(bb.xmax - x_right)
        assert abs(left_dist - edge_offset) < TOL, f"Left small hole center-to-left-edge expected {edge_offset}, got {left_dist}"
        assert abs(right_dist - edge_offset) < TOL, f"Right small hole center-to-right-edge expected {edge_offset}, got {right_dist}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00034239/gpt_generated.stl')
