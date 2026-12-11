import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        L = 130.0   # overall length in X (10-15x the height), increased to satisfy margins
        H = 10.0    # overall height in Y
        T = 4.0     # extrusion thickness in Z (slight)
    
        # Hole rectangles (each slightly less than half the base size)
        hole_L = 50.0  # must be < L/2 (=65) -> OK
        hole_H = 4.0   # must be < H/2 (=5)  -> OK
    
        # Placement controls: keep margins, keep gap between holes
        margin_x = 8.0
        margin_y = 2.0
        gap = 10.0  # gap between inner edges of holes
    
        # Derived: symmetric centers along X
        hole_center_offset_x = gap / 2.0 + hole_L / 2.0  # ensures inner edges are gap/2 away from centerline
    
        # Sanity prints for params (not assertions; keep in debug style)
        print("[Params] Base L x H x T =", L, H, T)
        print("[Params] Hole hole_L x hole_H =", hole_L, hole_H)
        print("[Params] margin_x, margin_y, gap =", margin_x, margin_y, gap)
        print("[Params] hole center offsets (±x) =", hole_center_offset_x)
    
        # --- Step 1: Base extruded rectangle ---
        result = cq.Workplane("XY").rect(L, H).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = L * H * T
        print(f"[Step 1 - Base] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} (expected {L} x {H} x {T})")
        print(f"[Step 1 - Base] Volume: {s1.Volume():.3f} (expected {exp_vol1:.3f})")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] PASS={abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-H)<1e-6 and abs(bb1.zlen-T)<1e-6 and abs(s1.Volume()-exp_vol1)<1e-6}")
    
        # --- Step 2: Cut two symmetric rectangular holes from top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_center_offset_x, 0.0), (-hole_center_offset_x, 0.0)])
            .rect(hole_L, hole_H)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        removed_vol = 2.0 * hole_L * hole_H * T
        exp_vol2 = exp_vol1 - removed_vol
        print(f"[Step 2 - Holes] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} (expected unchanged {L} x {H} x {T})")
        print(f"[Step 2 - Holes] Volume: {s2.Volume():.3f} (expected {exp_vol2:.3f} = base - 2*hole prisms)")
        print(f"[Step 2 - Holes] Faces total: {result.faces().size()} (expected > 6 due to holes)")
        print(f"[Step 2 - Holes] Planar faces: {result.faces('%Plane').size()} (expected > 6)")
        print(f"[Step 2 - Holes] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0 for rectangular holes)")
        print(f"[Step 2 - Holes] PASS={abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-H)<1e-6 and abs(bb2.zlen-T)<1e-6 and abs(s2.Volume()-exp_vol2)/exp_vol2 < 1e-6}")
    
        # --- Step 3: Feature placement checks (margins / gap) via computed geometry (prints only) ---
        left_hole_xmin = -hole_center_offset_x - hole_L / 2.0
        left_hole_xmax = -hole_center_offset_x + hole_L / 2.0
        right_hole_xmin = hole_center_offset_x - hole_L / 2.0
        right_hole_xmax = hole_center_offset_x + hole_L / 2.0
    
        base_xmin = -L / 2.0
        base_xmax = L / 2.0
    
        hole_ymin = -hole_H / 2.0
        hole_ymax = hole_H / 2.0
        base_ymin = -H / 2.0
        base_ymax = H / 2.0
    
        min_margin_left = left_hole_xmin - base_xmin
        min_margin_right = base_xmax - right_hole_xmax
        min_margin_y_bottom = hole_ymin - base_ymin
        min_margin_y_top = base_ymax - hole_ymax
        actual_gap = right_hole_xmin - left_hole_xmax
    
        print(f"[Step 3 - Layout] X margins: left={min_margin_left:.3f}, right={min_margin_right:.3f} (expected >= {margin_x})")
        print(f"[Step 3 - Layout] Y margins: bottom={min_margin_y_bottom:.3f}, top={min_margin_y_top:.3f} (expected >= {margin_y})")
        print(f"[Step 3 - Layout] Hole-to-hole gap (inner edges): {actual_gap:.3f} (expected >= {gap})")
        print(f"[Step 3 - Layout] PASS={min_margin_left>=margin_x and min_margin_right>=margin_x and min_margin_y_bottom>=margin_y and min_margin_y_top>=margin_y and actual_gap>=gap}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Volume matches base minus two rectangular prisms
        vol = result.val().Volume()
        assert abs(vol - exp_vol2) / exp_vol2 < 1e-6, f"Volume: expected {exp_vol2}, got {vol}"
    
        # Hole sanity: no cylindrical faces, increased planar faces
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        planar_count = result.faces("%Plane").size()
        assert planar_count > 6, f"Planar faces: expected >6 after rectangular cutouts, got {planar_count}"
    
        # Deterministic planar face count for 2 through-rectangular holes in a box:
        # 2 (top/bottom) + 4 outer sides + 8 inner walls = 14
        assert planar_count == 14, f"Planar face count: expected 14 (2+4+8), got {planar_count}"
    
        # Symmetry: center of mass at origin in X and Y for symmetric holes; Z at mid-thickness
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z - T / 2.0) < 1e-6, f"Center of mass Z: expected {T/2.0}, got {com.z}"
    
        # Layout constraints (holes not touching edges or each other)
        assert min_margin_left >= margin_x - 1e-9, f"Left X margin: expected >= {margin_x}, got {min_margin_left}"
        assert min_margin_right >= margin_x - 1e-9, f"Right X margin: expected >= {margin_x}, got {min_margin_right}"
        assert min_margin_y_bottom >= margin_y - 1e-9, f"Bottom Y margin: expected >= {margin_y}, got {min_margin_y_bottom}"
        assert min_margin_y_top >= margin_y - 1e-9, f"Top Y margin: expected >= {margin_y}, got {min_margin_y_top}"
        assert actual_gap >= gap - 1e-9, f"Hole-to-hole gap: expected >= {gap}, got {actual_gap}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521437/gpt_generated.stl')
