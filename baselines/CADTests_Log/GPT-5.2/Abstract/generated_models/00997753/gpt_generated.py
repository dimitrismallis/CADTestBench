import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_size = 100.0
        outer_corner_r = 10.0
        height = 40.0
    
        wall = 5.0
        inner_size = outer_size - 2.0 * wall
        inner_corner_r = 7.0
    
        TOL = 1e-2
    
        print("[Params] outer_size, outer_corner_r, height:", outer_size, outer_corner_r, height)
        print("[Params] inner_size, inner_corner_r, wall:", inner_size, inner_corner_r, wall)
        print("[Params] Checks:",
              "outer_corner_r <= outer_size/2 ?",
              outer_corner_r <= outer_size/2,
              "| inner_corner_r <= inner_size/2 ?",
              inner_corner_r <= inner_size/2)
    
        # --- Step 1: Outer rounded-square profile (2D) + extrude ---
        outer_core = outer_size - 2.0 * outer_corner_r
        result = (
            cq.Workplane("XY")
            .rect(outer_core, outer_core)
            .offset2D(outer_corner_r, kind="arc")
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        cyl1 = result.faces("%Cylinder").size()
        print("[Step 1 - Outer body] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} "
              f"(expected {outer_size:.2f}, {outer_size:.2f}, {height:.2f})")
        print(f"[Step 1 - Outer body] Volume: {s1.Volume():.2f}")
        print(f"[Step 1 - Outer body] Faces total: {result.faces().size()} (expected >= 6)")
        print(f"[Step 1 - Outer body] Planar faces: {result.faces('%Plane').size()} (expected >= 2)")
        print(f"[Step 1 - Outer body] Cylindrical faces: {cyl1} (expected 4 from the 4 rounded corners)")
        print(f"[Step 1 - Outer body] PASS/MISMATCH: "
              f"{'PASS' if abs(bb1.xlen-outer_size)<TOL and abs(bb1.ylen-outer_size)<TOL and abs(bb1.zlen-height)<TOL and cyl1==4 else 'MISMATCH: dims or corner rounding unexpected'}")
    
        # --- Step 2: Inner rounded-square profile on top + cut down full height ---
        inner_core = inner_size - 2.0 * inner_corner_r
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(inner_core, inner_core)
            .offset2D(inner_corner_r, kind="arc")
            .cutBlind(-height)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cyl2 = result.faces("%Cylinder").size()
        print("[Step 2 - Pocket cut] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} "
              f"(expected {outer_size:.2f}, {outer_size:.2f}, {height:.2f})")
        print(f"[Step 2 - Pocket cut] Volume: {s2.Volume():.2f} (should be less than Step 1: {s1.Volume():.2f})")
        print(f"[Step 2 - Pocket cut] Faces total: {result.faces().size()}")
        print(f"[Step 2 - Pocket cut] Planar faces: {result.faces('%Plane').size()} (expected >= 2)")
        print(f"[Step 2 - Pocket cut] Cylindrical faces: {cyl2} (expected 8 total: 4 outer + 4 inner)")
        print(f"[Step 2 - Pocket cut] PASS/MISMATCH: "
              f"{'PASS' if abs(bb2.xlen-outer_size)<TOL and abs(bb2.ylen-outer_size)<TOL and abs(bb2.zlen-height)<TOL and s2.Volume() < s1.Volume() and cyl2==8 else 'MISMATCH: cut/rounding unexpected'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_size) < TOL, f"Overall X length: expected {outer_size}, got {bb.xlen}"
        assert abs(bb.ylen - outer_size) < TOL, f"Overall Y length: expected {outer_size}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
    
        # Single solid
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        # Rounded corners evidence: 4 cylindrical faces on outer corners + 4 on inner pocket corners
        cyl_total = final.faces("%Cylinder").size()
        assert cyl_total == 8, f"Cylindrical faces: expected 8 (4 outer + 4 inner), got {cyl_total}"
    
        # Cavity check at center mid-height
        z_mid = bb.zmin + height * 0.5
        assert not solid.isInside((0, 0, z_mid), tolerance=1e-6), \
            "Center point mid-height: expected NOT inside (cavity), but it is inside."
    
        # Wall check at mid-height
        x_in_wall = (outer_size * 0.5) - (wall * 0.5)
        assert solid.isInside((x_in_wall, 0, z_mid), tolerance=1e-6), \
            f"Wall region point: expected inside solid at x={x_in_wall}, got outside."
    
        # Volume sanity
        assert solid.Volume() > 0, f"Volume: expected > 0, got {solid.Volume()}"
        assert solid.Volume() < s1.Volume(), f"Volume after cut: expected < {s1.Volume()}, got {solid.Volume()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997753/gpt_generated.stl')
