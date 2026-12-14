import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        side = 1.00328
        height = 0.271665
        rot_z_deg = 22.4
        rot_x_deg = -90.0
        tx, ty, tz = (-0.176576, 0.0, 0.286546)
    
        n = 8
        R = side / (2.0 * math.sin(math.pi / n))      # circumradius
        apothem = R * math.cos(math.pi / n)
    
        TOL = 1e-4
    
        # --- Step 1: Create regular octagon 2D profile (wire) on XY ---
        pts = []
        for k in range(n):
            ang = 2.0 * math.pi * k / n
            pts.append((R * math.cos(ang), R * math.sin(ang)))
    
        wp = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        wire_shape = wp.val()
        bb1 = wire_shape.BoundingBox()
        print("[Step 1 - Octagon wire] Computed circumradius R:", R)
        print("[Step 1 - Octagon wire] Computed apothem a:", apothem)
        print(f"[Step 1 - Octagon wire] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected z~0)")
        print(f"[Step 1 - Octagon wire] Expected across-flats (2*apothem): {2*apothem:.6f}")
        print(f"[Step 1 - Octagon wire] Expected across-corners (2*R): {2*R:.6f}")
        print(f"[Step 1 - Octagon wire] Edges: {wp.edges().size()} (expected: 8)")
        print(f"[Step 1 - Octagon wire] PASS?"
              f" {('PASS' if abs(bb1.zlen) < 1e-6 and wp.edges().size() == 8 else 'MISMATCH')}")
    
        # --- Step 2: Extrude to height (initially from z=0..height) ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        area_expected = n * (side ** 2) / (4.0 * math.tan(math.pi / n))
        vol_expected2 = area_expected * height
        center2 = solid2.Center()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected z={height:.6f})")
        print(f"[Step 2 - Extrude] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected 0..{height:.6f})")
        print(f"[Step 2 - Extrude] Center: ({center2.x:.6f}, {center2.y:.6f}, {center2.z:.6f}) (expected z~{height/2:.6f})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.9f} ; Expected ~ {vol_expected2:.9f}")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected: 10)")
        print(f"[Step 2 - Extrude] PASS?"
              f" {('PASS' if abs(bb2.zlen - height) < TOL and abs(vol2 - vol_expected2)/vol_expected2 < 1e-3 else 'MISMATCH')}")
    
        # --- Step 3: Center the solid about origin in Z (move centroid to z=0 before rotations) ---
        result = result.translate((0.0, 0.0, -height / 2.0))
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        center3 = solid3.Center()
        print(f"[Step 3 - Center Z] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} (expected ~{-height/2:.6f}..{height/2:.6f})")
        print(f"[Step 3 - Center Z] Center: ({center3.x:.6f}, {center3.y:.6f}, {center3.z:.6f}) (expected ~0,0,0)")
        print(f"[Step 3 - Center Z] Volume: {vol3:.9f} (expected unchanged ~{vol_expected2:.9f})")
        print(f"[Step 3 - Center Z] PASS?"
              f" {('PASS' if abs(center3.z) < 1e-6 and abs(vol3 - vol2) < 1e-7 else 'MISMATCH')}")
    
        # --- Step 4: Rotate about global Z by +22.4 degrees ---
        result = result.rotate((0, 0, 0), (0, 0, 1), rot_z_deg)
    
        # --- Debug: Step 4 ---
        solid4 = result.val()
        bb4 = solid4.BoundingBox()
        vol4 = solid4.Volume()
        center4 = solid4.Center()
        print(f"[Step 4 - Rotate Z] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Rotate Z] Center: ({center4.x:.6f}, {center4.y:.6f}, {center4.z:.6f}) (expected near 0,0,0)")
        print(f"[Step 4 - Rotate Z] Volume: {vol4:.9f} (expected unchanged)")
        print(f"[Step 4 - Rotate Z] PASS?"
              f" {('PASS' if abs(vol4 - vol2) < 1e-7 and abs(center4.z) < 1e-6 else 'MISMATCH')}")
    
        # --- Step 5: Rotate about global X by -90 degrees ---
        result = result.rotate((0, 0, 0), (1, 0, 0), rot_x_deg)
    
        # --- Debug: Step 5 ---
        solid5 = result.val()
        bb5 = solid5.BoundingBox()
        vol5 = solid5.Volume()
        center5 = solid5.Center()
        print(f"[Step 5 - Rotate X] BoundingBox: x={bb5.xlen:.6f}, y={bb5.ylen:.6f}, z={bb5.zlen:.6f}")
        print(f"[Step 5 - Rotate X] Expected thickness along Y ~ {height:.6f}")
        print(f"[Step 5 - Rotate X] Center: ({center5.x:.6f}, {center5.y:.6f}, {center5.z:.6f}) (expected near 0,0,0)")
        print(f"[Step 5 - Rotate X] Volume: {vol5:.9f} (expected unchanged)")
        print(f"[Step 5 - Rotate X] PASS?"
              f" {('PASS' if abs(bb5.ylen - height) < 1e-3 and abs(center5.y) < 1e-6 and abs(vol5 - vol2) < 1e-7 else 'MISMATCH')}")
    
        # --- Step 6: Translate to final position ---
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 6 ---
        solid6 = result.val()
        bb6 = solid6.BoundingBox()
        vol6 = solid6.Volume()
        center6 = solid6.Center()
        print(f"[Step 6 - Translate] BoundingBox: x={bb6.xlen:.6f}, y={bb6.ylen:.6f}, z={bb6.zlen:.6f}")
        print(f"[Step 6 - Translate] Volume: {vol6:.9f} (expected unchanged)")
        print(f"[Step 6 - Translate] Center: ({center6.x:.6f}, {center6.y:.6f}, {center6.z:.6f}) (expected {tx}, {ty}, {tz})")
        print(f"[Step 6 - Translate] PASS?"
              f" {('PASS' if abs(center6.x - tx) < 1e-6 and abs(center6.y - ty) < 1e-6 and abs(center6.z - tz) < 1e-6 else 'MISMATCH')}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
        center = final_solid.Center()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 10, f"Faces: expected 10 (8 sides + top + bottom), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 10, f"Planar faces: expected 10, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        area_expected = n * (side ** 2) / (4.0 * math.tan(math.pi / n))
        vol_expected = area_expected * height
        rel_err = abs(vol - vol_expected) / vol_expected
        assert rel_err < 1e-3, f"Volume: expected ~{vol_expected}, got {vol}, rel_err={rel_err}"
    
        assert abs(bb.ylen - height) < 1e-3, f"Y extent: expected ~{height} after rotation about X, got {bb.ylen}"
    
        assert abs(center.x - tx) < 1e-6, f"Center X: expected {tx}, got {center.x}"
        assert abs(center.y - ty) < 1e-6, f"Center Y: expected {ty}, got {center.y}"
        assert abs(center.z - tz) < 1e-6, f"Center Z: expected {tz}, got {center.z}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670441/gpt_generated.stl')
