import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def _bb_str(shape):
        bb = shape.BoundingBox()
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} | "
            f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
            f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
        )
    
    
    def _make_face_from_polyline_xz(pts):
        w = cq.Workplane("XZ").polyline(pts).close().wire().val()
        return cq.Face.makeFromWires(w)
    
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters ---
        L = 0.525   # length (X)
        W = 0.75    # width (Y extrusion distance)
        H = 0.1125  # base block height (Z)
        short_base = 0.3
        trap_h = H
        TOL = 1e-6
    
        expected_base_vol = L * W * H
        expected_trap_area = (short_base + L) / 2.0 * trap_h
        expected_trap_vol = expected_trap_area * W
        expected_total_vol = expected_base_vol + expected_trap_vol
    
        print("[Step 1 - Params]")
        print(f"  L={L}, W={W}, H={H}, short_base={short_base}, trap_h={trap_h}")
        print(f"  expected_total_vol={expected_total_vol:.9f}")
    
        # --- Step 2: Base rectangle face in XZ ---
        base_pts = [
            (-L / 2.0, 0.0),
            ( L / 2.0, 0.0),
            ( L / 2.0, H),
            (-L / 2.0, H),
        ]
        base_face = _make_face_from_polyline_xz(base_pts)
    
        # --- Debug: Step 2 ---
        print("[Step 2 - Base rectangle face]")
        print(f"  Face area={base_face.Area():.9f} (expected {L*H:.9f})")
        print(f"  Face BB: {_bb_str(base_face)}")
        print(f"  PASS/MISMATCH area: {'PASS' if abs(base_face.Area() - (L*H)) < 1e-9 else 'MISMATCH'}")
    
        # --- Step 3: Trapezium face in XZ (small base attached at z=H) ---
        trap_pts = [
            (-short_base / 2.0, H),
            ( short_base / 2.0, H),
            ( L / 2.0, H + trap_h),
            (-L / 2.0, H + trap_h),
        ]
        trap_face = _make_face_from_polyline_xz(trap_pts)
    
        # --- Debug: Step 3a ---
        print("[Step 3a - Trapezium face]")
        print(f"  Face area={trap_face.Area():.9f} (expected {expected_trap_area:.9f})")
        print(f"  Face BB: {_bb_str(trap_face)}")
        print(f"  PASS/MISMATCH area: {'PASS' if abs(trap_face.Area() - expected_trap_area) < 1e-9 else 'MISMATCH'}")
    
        # --- Step 3b: Extrude both faces along +Y by W, then union (no centering yet) ---
        base_solid = cq.Workplane("XZ").add(base_face).extrude(W)
        trap_solid = cq.Workplane("XZ").add(trap_face).extrude(W)
        combined = base_solid.union(trap_solid)
    
        # --- Debug: Step 3b ---
        bb3 = combined.val().BoundingBox()
        vol3 = combined.val().Volume()
        print("[Step 3b - Extrude + union (pre-centering)]")
        print(f"  BB: xlen={bb3.xlen:.6f} (exp {L:.6f}), ylen={bb3.ylen:.6f} (exp {W:.6f}), zlen={bb3.zlen:.6f} (exp {2*H:.6f})")
        print(f"  BB y-range (pre-centering): ymin={bb3.ymin:.6f}, ymax={bb3.ymax:.6f} (expect span of {W:.6f})")
        print(f"  BB zmin={bb3.zmin:.6f} (exp 0.000000), zmax={bb3.zmax:.6f} (exp {2*H:.6f})")
        print(f"  Volume={vol3:.9f} (expected {expected_total_vol:.9f})")
        print(f"  Solids={combined.solids().size()}, Faces={combined.faces().size()}, CylFaces={combined.faces('%Cylinder').size()}")
        ok_bb = (
            abs(bb3.xlen - L) < 1e-6 and abs(bb3.ylen - W) < 1e-6 and abs(bb3.zlen - 2*H) < 1e-6
            and abs(bb3.zmin - 0.0) < 1e-6
        )
        ok_vol = abs(vol3 - expected_total_vol) / expected_total_vol < 1e-6
        print(f"  PASS/MISMATCH (pre-centering) BB: {'PASS' if ok_bb else 'MISMATCH'} | Volume: {'PASS' if ok_vol else 'MISMATCH'}")
    
        # --- Step 4: Centering (X,Y about 0) and keep zmin at 0 ---
        bb4 = combined.val().BoundingBox()
        dx_center = -(bb4.xmin + bb4.xmax) / 2.0
        dy_center = -(bb4.ymin + bb4.ymax) / 2.0
        dz_bottom = -bb4.zmin
        result = combined.translate((dx_center, dy_center, dz_bottom))
    
        # --- Debug: Step 4 ---
        bb4b = result.val().BoundingBox()
        com4 = cq.Shape.centerOfMass(result.val())
        print("[Step 4 - Centering translation]")
        print(f"  Applied translation: ({dx_center:.9f}, {dy_center:.9f}, {dz_bottom:.9f})")
        print(f"  BB after: {_bb_str(result.val())}")
        print(f"  COM after: ({com4.x:.9f}, {com4.y:.9f}, {com4.z:.9f})")
        ok_center = (
            abs((bb4b.xmin + bb4b.xmax) / 2.0) < 1e-6 and
            abs((bb4b.ymin + bb4b.ymax) / 2.0) < 1e-6 and
            abs(bb4b.zmin) < 1e-6
        )
        print(f"  PASS/MISMATCH centering: {'PASS' if ok_center else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (2 * H)) < TOL, f"Overall Z height: expected {2*H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at z=0: expected zmin 0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"Centered in X: expected center 0, got {(bb.xmin+bb.xmax)/2}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Centered in Y: expected center 0, got {(bb.ymin+bb.ymax)/2}"
    
        assert abs(vol - expected_total_vol) / expected_total_vol < 1e-6, (
            f"Volume: expected {expected_total_vol}, got {vol}"
        )
    
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Containment checks: upper tier exists
        assert final.isInside((0, 0, 1.5 * H), tolerance=1e-7), (
            "Containment: expected point (0,0,1.5H) inside the upper tier, but it is not."
        )
        assert not final.isInside((L / 2 * 0.99, 0, H + 1e-4), tolerance=1e-7), (
            "Containment: expected near-edge point at z just above H to be outside (due to taper), but it is inside."
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681760/gpt_generated.stl')
