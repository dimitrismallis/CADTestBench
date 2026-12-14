import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt; CadQuery interprets as mm by default)
        L = 1.5
        W = 0.83721
        H = 0.07849
        TOL = 1e-6
    
        # --- Step 1: Create rectangular prism (base centered on origin in XY plane) ---
        # centered in X and Y, but not in Z: base at Z=0, top at Z=H
        result = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
    
        print("[Step 1 - Rectangular prism] BoundingBox:")
        print(f"  xlen={bb.xlen:.8f} (expected {L:.8f}), xmin={bb.xmin:.8f}, xmax={bb.xmax:.8f} (expected ±{L/2:.8f})")
        print(f"  ylen={bb.ylen:.8f} (expected {W:.8f}), ymin={bb.ymin:.8f}, ymax={bb.ymax:.8f} (expected ±{W/2:.8f})")
        print(f"  zlen={bb.zlen:.8f} (expected {H:.8f}), zmin={bb.zmin:.8f} (expected 0), zmax={bb.zmax:.8f} (expected {H:.8f})")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.12f} (expected {expected_vol:.12f})")
        print(f"[Step 1 - Rectangular prism] Faces: {result.faces().size()} (expected 6)")
        print(
            "[Step 1 - Rectangular prism] "
            + (
                "PASS"
                if (abs(bb.xlen - L) < 1e-8 and abs(bb.ylen - W) < 1e-8 and abs(bb.zlen - H) < 1e-8
                    and abs(bb.xmin + L/2) < 1e-8 and abs(bb.xmax - L/2) < 1e-8
                    and abs(bb.ymin + W/2) < 1e-8 and abs(bb.ymax - W/2) < 1e-8
                    and abs(bb.zmin - 0.0) < 1e-8 and abs(bb.zmax - H) < 1e-8
                    and abs(vol - expected_vol) / expected_vol < 1e-9
                    and result.faces().size() == 6)
                else "MISMATCH: dimensions/placement/volume/faces not as expected"
            )
        )
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        assert abs(bb.xmin + L/2) < TOL and abs(bb.xmax - L/2) < TOL, (
            f"X centering: expected xmin=-{L/2}, xmax=+{L/2}; got xmin={bb.xmin}, xmax={bb.xmax}"
        )
        assert abs(bb.ymin + W/2) < TOL and abs(bb.ymax - W/2) < TOL, (
            f"Y centering: expected ymin=-{W/2}, ymax=+{W/2}; got ymin={bb.ymin}, ymax={bb.ymax}"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - H) < TOL, (
            f"Base on XY plane: expected zmin=0 and zmax={H}; got zmin={bb.zmin}, zmax={bb.zmax}"
        )
    
        expected_vol = L * W * H
        assert abs(vol - expected_vol) < max(TOL, expected_vol * 1e-9), (
            f"Volume: expected {expected_vol}, got {vol}"
        )
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL and abs(com.y - 0.0) < TOL, (
            f"Center of mass XY: expected (0,0), got ({com.x},{com.y})"
        )
        assert abs(com.z - H/2) < TOL, f"Center of mass Z: expected {H/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009863/gpt_generated.stl')
