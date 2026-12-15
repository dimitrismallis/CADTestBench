import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        R_outer = 30.0
        R_inner = 24.0
        offset_x = 10.0
        thickness = 8.0
    
        EPS = 0.5
        TOL = 1e-2
    
        def make_profile() -> cq.Workplane:
            # Outer circle at origin; inner circle offset in +X.
            # Nested wire should become a hole on extrusion.
            return (
                cq.Workplane("XY")
                .circle(R_outer)
                .center(offset_x, 0)
                .circle(R_inner)
                .center(-offset_x, 0)
            )
    
        # --- Step 1: Profile sanity check via thin extrusion (do NOT reuse the same pending-wire WP) ---
        thin = make_profile().extrude(EPS)
    
        # --- Debug: Step 1 ---
        s1 = thin.val()
        bb1 = s1.BoundingBox()
        v1 = s1.Volume()
        cyl1 = thin.faces("%Cylinder").size()
        plane1 = thin.faces("%Plane").size()
        print(f"[Step 1 - Profile (via thin extrude)] BB (x,y,z): {bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected z≈{EPS:.2f})")
        print(f"[Step 1 - Profile (via thin extrude)] Volume: {v1:.2f} (expected >0)")
        print(f"[Step 1 - Profile (via thin extrude)] Solids: {thin.solids().size()} (expected: 1)")
        print(f"[Step 1 - Profile (via thin extrude)] Faces: total={thin.faces().size()}, planar={plane1}, cylindrical={cyl1} (expected planar>=2, cylindrical>=2)")
        print(f"[Step 1 - Profile (via thin extrude)] PASS/MISMATCH: {'PASS' if abs(bb1.zlen-EPS)<TOL and thin.solids().size()==1 else 'MISMATCH'}")
    
        # --- Step 2: Extrude to final thickness (rebuild profile) ---
        result = make_profile().extrude(thickness)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        v2 = s2.Volume()
        cyl2 = result.faces("%Cylinder").size()
        plane2 = result.faces("%Plane").size()
        print(f"[Step 2 - Final extrude] BB (x,y,z): {bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected z={thickness:.2f})")
        print(f"[Step 2 - Final extrude] Volume: {v2:.2f} (expected >0)")
        print(f"[Step 2 - Final extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Final extrude] Faces: total={result.faces().size()}, planar={plane2}, cylindrical={cyl2} (expected planar>=2, cylindrical>=2)")
        print(f"[Step 2 - Final extrude] PASS/MISMATCH: {'PASS' if abs(bb2.zlen-thickness)<TOL and result.solids().size()==1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(bb.zlen - thickness) < TOL, f"Thickness (Z): expected {thickness}, got {bb.zlen}"
    
        # Envelope checks
        assert abs(bb.ylen - 2 * R_outer) < 0.2, f"Overall Y span: expected {2*R_outer}, got {bb.ylen}"
        assert bb.xlen <= 2 * R_outer + 0.2, f"Overall X span: expected <= {2*R_outer+0.2}, got {bb.xlen}"
    
        # Symmetry about X axis (top/bottom in Y)
        assert abs(bb.ymin + bb.ymax) < 0.1, f"Y symmetry: expected ymin≈-ymax, got ymin={bb.ymin}, ymax={bb.ymax}"
    
        # Curved side faces exist
        cyl = result.faces("%Cylinder").size()
        assert cyl >= 2, f"Cylindrical faces: expected >=2, got {cyl}"
    
        # Volume bounds
        outer_disk_vol = math.pi * (R_outer ** 2) * thickness
        v = result.val().Volume()
        assert v < outer_disk_vol, f"Volume upper bound: expected < outer disk vol {outer_disk_vol:.2f}, got {v:.2f}"
        assert v > 0.05 * outer_disk_vol, f"Volume lower bound: expected > 5% of outer disk vol {0.05*outer_disk_vol:.2f}, got {v:.2f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00673733/gpt_generated.stl')
