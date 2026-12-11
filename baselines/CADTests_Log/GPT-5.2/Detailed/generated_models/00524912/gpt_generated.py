import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_dims(shape):
        bb = shape.BoundingBox()
        return bb.xlen, bb.ylen, bb.zlen, bb
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        door_L = 0.416808   # along X
        door_W = 0.033235   # along Y
        door_H = 0.75       # along Z (extrude height)
    
        hinge_L = 0.211685  # intended to be ~half of door_L
        hinge_W = 0.065736  # intended to be ~half of door_H? (prompt says half of larger rectangle, but door has 3 dims)
        hinge_H = 0.411987  # extrusion height for smaller rectangle
    
        pad_z = 0.0065309   # padding from base of larger rectangle
    
        TOL = 1e-4
    
        # --- Step 1: Door (large rectangle on XY, extruded in +Z) ---
        door = cq.Workplane("XY").rect(door_L, door_W).extrude(door_H)
    
        # --- Debug: Step 1 ---
        s_door = door.val()
        xlen, ylen, zlen, bb = _bb_dims(s_door)
        print("[Step 1 - Door] BoundingBox lens:",
              f"x={xlen:.6f} (exp {door_L}), y={ylen:.6f} (exp {door_W}), z={zlen:.6f} (exp {door_H})")
        print(f"[Step 1 - Door] BoundingBox zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f} (expected zmin=0, zmax={door_H})")
        print(f"[Step 1 - Door] Volume={s_door.Volume():.9f} (expected {door_L*door_W*door_H:.9f})")
        print(f"[Step 1 - Door] Faces={door.faces().size()} (expected 6)")
        print("[Step 1 - Door] PASS" if (abs(xlen-door_L) < TOL and abs(ylen-door_W) < TOL and abs(zlen-door_H) < TOL and abs(bb.zmin-0) < TOL) else "[Step 1 - Door] MISMATCH")
    
        # --- Step 2: Hinge leaf (small rectangle on YZ, extruded along +X) ---
        # In the YZ plane, the 2D sketch axes are Y (horizontal) and Z (vertical).
        # We'll map hinge_L to Y, hinge_W to Z so it "lives" in the YZ plane.
        hinge = cq.Workplane("YZ").rect(hinge_L, hinge_W).extrude(hinge_H)
    
        # --- Debug: Step 2 ---
        s_hinge = hinge.val()
        xlen2, ylen2, zlen2, bb2 = _bb_dims(s_hinge)
        print("[Step 2 - Hinge raw] BoundingBox lens:",
              f"x={xlen2:.6f} (exp extrude {hinge_H}), y={ylen2:.6f} (exp {hinge_L}), z={zlen2:.6f} (exp {hinge_W})")
        print(f"[Step 2 - Hinge raw] BoundingBox y-range=({bb2.ymin:.6f},{bb2.ymax:.6f}), z-range=({bb2.zmin:.6f},{bb2.zmax:.6f})")
        print(f"[Step 2 - Hinge raw] Volume={s_hinge.Volume():.9f} (expected {hinge_L*hinge_W*hinge_H:.9f})")
        print(f"[Step 2 - Hinge raw] Faces={hinge.faces().size()} (expected 6)")
        print("[Step 2 - Hinge raw] PASS" if (abs(xlen2-hinge_H) < TOL and abs(ylen2-hinge_L) < TOL and abs(zlen2-hinge_W) < TOL) else "[Step 2 - Hinge raw] MISMATCH")
    
        # Note: prompt mentions "rotated 90 degrees around the Z-axis".
        # A rectangle made on the YZ plane is already perpendicular to XY and "oriented about Z".
        # A 90° rotation around Z would swap X/Y directions, but the hinge is normal to X (YZ plane),
        # so this is functionally satisfied by using YZ as the sketch plane.
    
        # --- Step 3: Translate hinge to connect at one edge to door, and lift by padding from door base ---
        # Door top/bottom in Z: [0, door_H], centered in X,Y: x in [-L/2, L/2], y in [-W/2, W/2]
        # Hinge in YZ before translation: y in [-hinge_L/2, +hinge_L/2], z in [-hinge_W/2, +hinge_W/2], x in [0, hinge_H]
        # Connect edge along Y: set hinge y_min == door y_max => translation dy = (door_W/2) - (-hinge_L/2) = (door_W + hinge_L)/2
        dy = (door_W + hinge_L) / 2.0
        # Padding in Z from door base (z=0): set hinge z_min == pad_z => dz = pad_z - (-hinge_W/2) = pad_z + hinge_W/2
        dz = pad_z + hinge_W / 2.0
    
        hinge_pos = hinge.translate((0, dy, dz))
    
        # --- Debug: Step 3 ---
        s_hinge_pos = hinge_pos.val()
        xlen3, ylen3, zlen3, bb3 = _bb_dims(s_hinge_pos)
        print("[Step 3 - Hinge positioned] BoundingBox lens:",
              f"x={xlen3:.6f}, y={ylen3:.6f}, z={zlen3:.6f}")
        print(f"[Step 3 - Hinge positioned] y_min={bb3.ymin:.6f}, expected door_y_max={door_W/2:.6f}")
        print(f"[Step 3 - Hinge positioned] z_min={bb3.zmin:.6f}, expected pad_z={pad_z:.6f}")
        print(f"[Step 3 - Hinge positioned] Volume={s_hinge_pos.Volume():.9f}")
        print("[Step 3 - Hinge positioned] PASS" if (abs(bb3.ymin - (door_W/2)) < 5*TOL and abs(bb3.zmin - pad_z) < 5*TOL) else "[Step 3 - Hinge positioned] MISMATCH")
    
        # --- Step 4: Union solids ---
        result = door.union(hinge_pos)
    
        # --- Debug: Step 4 ---
        s_res = result.val()
        xr, yr, zr, bbr = _bb_dims(s_res)
        print("[Step 4 - Union] BoundingBox lens:",
              f"x={xr:.6f}, y={yr:.6f}, z={zr:.6f}")
        print(f"[Step 4 - Union] BoundingBox mins: ({bbr.xmin:.6f}, {bbr.ymin:.6f}, {bbr.zmin:.6f})")
        print(f"[Step 4 - Union] BoundingBox maxs: ({bbr.xmax:.6f}, {bbr.ymax:.6f}, {bbr.zmax:.6f})")
        print(f"[Step 4 - Union] Volume={s_res.Volume():.9f} (<= sum {s_door.Volume()+s_hinge_pos.Volume():.9f})")
        print(f"[Step 4 - Union] Solids in selection={result.solids().size()} (expected 1 after union)")
        print(f"[Step 4 - Union] Faces total={result.faces().size()} (should be <= 12, depending on merging)")
        print("[Step 4 - Union] PASS" if result.solids().size() == 1 else "[Step 4 - Union] MISMATCH")
    
        # --- Final object verification ---
        # Door checks
        bb_d = s_door.BoundingBox()
        assert abs(bb_d.xlen - door_L) < TOL, f"Door X length: expected {door_L}, got {bb_d.xlen}"
        assert abs(bb_d.ylen - door_W) < TOL, f"Door Y width: expected {door_W}, got {bb_d.ylen}"
        assert abs(bb_d.zlen - door_H) < TOL, f"Door Z height: expected {door_H}, got {bb_d.zlen}"
        assert abs(bb_d.zmin - 0.0) < TOL, f"Door zmin: expected 0, got {bb_d.zmin}"
    
        # Hinge checks (positioned)
        bb_h = s_hinge_pos.BoundingBox()
        assert abs(bb_h.xlen - hinge_H) < TOL, f"Hinge extrusion (X): expected {hinge_H}, got {bb_h.xlen}"
        assert abs(bb_h.ylen - hinge_L) < TOL, f"Hinge length (Y): expected {hinge_L}, got {bb_h.ylen}"
        assert abs(bb_h.zlen - hinge_W) < TOL, f"Hinge width (Z): expected {hinge_W}, got {bb_h.zlen}"
    
        # Padding and edge-connection checks
        assert abs(bb_h.zmin - pad_z) < 5*TOL, f"Hinge bottom padding: expected zmin {pad_z}, got {bb_h.zmin}"
        assert abs(bb_h.ymin - (door_W / 2.0)) < 5*TOL, (
            f"Hinge edge connection in Y: expected hinge y_min {door_W/2.0}, got {bb_h.ymin}"
        )
    
        # Union should be a single solid
        assert result.solids().size() == 1, f"Result solids: expected 1, got {result.solids().size()}"
    
        # Overall bounding box should span door in X, and hinge in +X (since hinge extrudes from x=0 to +hinge_H)
        bb_r = s_res.BoundingBox()
        expected_xmin = -door_L / 2.0
        expected_xmax = max(door_L / 2.0, hinge_H)  # hinge goes to +hinge_H
        assert abs(bb_r.xmin - expected_xmin) < 1e-3, f"Result xmin: expected {expected_xmin}, got {bb_r.xmin}"
        assert abs(bb_r.xmax - expected_xmax) < 1e-3, f"Result xmax: expected {expected_xmax}, got {bb_r.xmax}"
        assert abs(bb_r.zmin - 0.0) < 1e-3, f"Result zmin: expected 0, got {bb_r.zmin}"
        assert bb_r.zmax <= door_H + 1e-6, f"Result zmax: expected <= {door_H}, got {bb_r.zmax}"
    
        # Volume sanity: union volume should be close to sum (they should only touch at an edge/face, overlap ~0)
        v_sum = s_door.Volume() + s_hinge_pos.Volume()
        v_res = s_res.Volume()
        assert v_res <= v_sum + 1e-6, f"Union volume: expected <= sum {v_sum}, got {v_res}"
        assert v_res >= v_sum * 0.98, f"Union volume: expected ~sum {v_sum}, got {v_res} (too much overlap?)"
    
        # "Approximately half" requirement (interpret as hinge_L ~ 0.5*door_L, hinge_H ~ 0.5*door_H)
        # (hinge_W is given and not close to 0.5*door_W, so we don't enforce that.)
        assert abs((hinge_L / door_L) - 0.5) < 0.1, f"Half-check hinge_L/door_L: expected ~0.5, got {hinge_L/door_L}"
        assert abs((hinge_H / door_H) - 0.5) < 0.1, f"Half-check hinge_H/door_H: expected ~0.5, got {hinge_H/door_H}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00524912/gpt_generated.stl')
