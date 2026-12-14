import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        height = 0.75
        diameter = 0.419231
        radius = diameter / 2  # ≈ 0.2096155
    
        # Centers in XY plane (the z coordinate is height/2, meaning base at z=0)
        cx1, cy1 = -0.09259, -0.022198
        cx2, cy2 =  0.082574, 0.01872
    
        print(f"[Params] height={height}, diameter={diameter:.6f}, radius={radius:.6f}")
        print(f"[Params] Center1=({cx1}, {cy1}), Center2=({cx2}, {cy2})")
    
        # --- Step 1: Create first cylinder ---
        # Cylinder centered at (cx1, cy1) in XY, spanning z=0 to z=height
        cyl1 = (
            cq.Workplane("XY")
            .center(cx1, cy1)
            .circle(radius)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol_single = math.pi * radius**2 * height
        print(f"[Step 1 - Cyl1] BoundingBox: x=[{bb1.xmin:.4f}, {bb1.xmax:.4f}], y=[{bb1.ymin:.4f}, {bb1.ymax:.4f}], z=[{bb1.zmin:.4f}, {bb1.zmax:.4f}]")
        print(f"[Step 1 - Cyl1] xlen={bb1.xlen:.4f}, ylen={bb1.ylen:.4f}, zlen={bb1.zlen:.4f}")
        print(f"[Step 1 - Cyl1] Volume: {vol1:.6f}, expected single cyl: {expected_vol_single:.6f}")
        print(f"[Step 1 - Cyl1] Expected xlen≈{diameter:.4f}, ylen≈{diameter:.4f}, zlen≈{height:.4f}")
        print(f"[Step 1 - Cyl1] xlen PASS={abs(bb1.xlen - diameter) < 0.001}, ylen PASS={abs(bb1.ylen - diameter) < 0.001}, zlen PASS={abs(bb1.zlen - height) < 0.001}")
        print(f"[Step 1 - Cyl1] X center≈{(bb1.xmin+bb1.xmax)/2:.5f} (expected {cx1})")
        print(f"[Step 1 - Cyl1] Y center≈{(bb1.ymin+bb1.ymax)/2:.5f} (expected {cy1})")
        print(f"[Step 1 - Cyl1] Faces: {cyl1.faces().size()} (expected 3 for a cylinder)")
    
        # --- Step 2: Create second cylinder ---
        cyl2 = (
            cq.Workplane("XY")
            .center(cx2, cy2)
            .circle(radius)
            .extrude(height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        print(f"[Step 2 - Cyl2] BoundingBox: x=[{bb2.xmin:.4f}, {bb2.xmax:.4f}], y=[{bb2.ymin:.4f}, {bb2.ymax:.4f}], z=[{bb2.zmin:.4f}, {bb2.zmax:.4f}]")
        print(f"[Step 2 - Cyl2] xlen={bb2.xlen:.4f}, ylen={bb2.ylen:.4f}, zlen={bb2.zlen:.4f}")
        print(f"[Step 2 - Cyl2] Volume: {vol2:.6f}, expected single cyl: {expected_vol_single:.6f}")
        print(f"[Step 2 - Cyl2] X center≈{(bb2.xmin+bb2.xmax)/2:.5f} (expected {cx2})")
        print(f"[Step 2 - Cyl2] Y center≈{(bb2.ymin+bb2.ymax)/2:.5f} (expected {cy2})")
        print(f"[Step 2 - Cyl2] Faces: {cyl2.faces().size()} (expected 3 for a cylinder)")
    
        # --- Step 3: Union the two cylinders ---
        result = cyl1.union(cyl2)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Distance between centers
        dist = math.sqrt((cx2 - cx1)**2 + (cy2 - cy1)**2)
        print(f"[Step 3 - Union] Distance between centers: {dist:.6f}, diameter: {diameter:.6f}")
        print(f"[Step 3 - Union] Circles overlap: {dist < diameter}")
        print(f"[Step 3 - Union] BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}], y=[{bb.ymin:.4f}, {bb.ymax:.4f}], z=[{bb.zmin:.4f}, {bb.zmax:.4f}]")
        print(f"[Step 3 - Union] xlen={bb.xlen:.4f}, ylen={bb.ylen:.4f}, zlen={bb.zlen:.4f}")
        print(f"[Step 3 - Union] Volume: {vol:.6f}")
        print(f"[Step 3 - Union] Volume < 2*single: {vol < 2*expected_vol_single} (overlap means union < sum)")
        print(f"[Step 3 - Union] Volume > single: {vol > expected_vol_single} (union > one cylinder)")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] zlen PASS={abs(bb.zlen - height) < 0.001}")
    
        # Verify z extents
        print(f"[Step 3 - Union] zmin≈{bb.zmin:.4f} (expected 0.0), zmax≈{bb.zmax:.4f} (expected {height})")
    
        # Check the overall bounding box in XY
        # The union bounding box should span from min(cx1-r, cx2-r) to max(cx1+r, cx2+r) in X
        expected_xmin = min(cx1 - radius, cx2 - radius)
        expected_xmax = max(cx1 + radius, cx2 + radius)
        expected_ymin = min(cy1 - radius, cy2 - radius)
        expected_ymax = max(cy1 + radius, cy2 + radius)
        print(f"[Step 3 - Union] Expected X: [{expected_xmin:.4f}, {expected_xmax:.4f}], got [{bb.xmin:.4f}, {bb.xmax:.4f}]")
        print(f"[Step 3 - Union] Expected Y: [{expected_ymin:.4f}, {expected_ymax:.4f}], got [{bb.ymin:.4f}, {bb.ymax:.4f}]")
        print(f"[Step 3 - Union] X PASS={abs(bb.xmin - expected_xmin) < 0.001 and abs(bb.xmax - expected_xmax) < 0.001}")
        print(f"[Step 3 - Union] Y PASS={abs(bb.ymin - expected_ymin) < 0.001 and abs(bb.ymax - expected_ymax) < 0.001}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Z extents: base at 0, top at height
        assert abs(bb_f.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - height) < TOL, f"zmax: expected {height}, got {bb_f.zmax}"
        assert abs(bb_f.zlen - height) < TOL, f"zlen: expected {height}, got {bb_f.zlen}"
    
        # X extents
        assert abs(bb_f.xmin - expected_xmin) < TOL, f"xmin: expected {expected_xmin:.4f}, got {bb_f.xmin:.4f}"
        assert abs(bb_f.xmax - expected_xmax) < TOL, f"xmax: expected {expected_xmax:.4f}, got {bb_f.xmax:.4f}"
    
        # Y extents
        assert abs(bb_f.ymin - expected_ymin) < TOL, f"ymin: expected {expected_ymin:.4f}, got {bb_f.ymin:.4f}"
        assert abs(bb_f.ymax - expected_ymax) < TOL, f"ymax: expected {expected_ymax:.4f}, got {bb_f.ymax:.4f}"
    
        # Volume: union volume must be between one cylinder and two cylinders
        assert vol_f > expected_vol_single, f"Volume should be > single cylinder ({expected_vol_single:.6f}), got {vol_f:.6f}"
        assert vol_f < 2 * expected_vol_single, f"Volume should be < 2 cylinders ({2*expected_vol_single:.6f}), got {vol_f:.6f}"
    
        # Cylindrical faces: at least 2 (one per cylinder, may merge)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces, got {cyl_faces}"
    
        # Planar faces: top and bottom (at least 2, may be more due to overlap geometry)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 2, f"Expected at least 2 planar faces (top/bottom), got {planar_faces}"
    
        # The solid should contain both center points at mid-height
        mid_z = height / 2
        shape = result.val()
        assert shape.isInside((cx1, cy1, mid_z)), f"Center1 ({cx1},{cy1},{mid_z}) should be inside the solid"
        assert shape.isInside((cx2, cy2, mid_z)), f"Center2 ({cx2},{cy2},{mid_z}) should be inside the solid"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Volume={vol_f:.6f}, zlen={bb_f.zlen:.4f}, cyl_faces={cyl_faces}, planar_faces={planar_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00671938/gpt_generated.stl')
