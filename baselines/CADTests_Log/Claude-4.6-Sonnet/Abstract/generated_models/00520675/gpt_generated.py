import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 40.0   # outer radius of annulus
        inner_radius = 30.0   # inner radius of annulus (hole)
        height = 50.0         # extrusion height
        wall_thickness = outer_radius - inner_radius  # 10mm
    
        # --- Step 1: Create the annulus sketch and extrude it ---
        # Draw outer circle, then subtract inner circle to form annulus ring
        # Use two circles: outer circle extrude, then cut inner cylinder
        annulus = (
            cq.Workplane("XY")
            .circle(outer_radius)   # outer circle
            .circle(inner_radius)   # inner circle (creates annulus via two wires)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = annulus.val().BoundingBox()
        print(f"[Step 1 - Annulus extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Annulus extrude] Expected: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={height:.2f}")
        vol = annulus.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        print(f"[Step 1 - Annulus extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        face_count = annulus.faces().size()
        print(f"[Step 1 - Annulus extrude] Face count: {face_count} (expected: 4 — top ring, bottom ring, outer cyl, inner cyl)")
        cyl_faces = annulus.faces("%Cylinder").size()
        print(f"[Step 1 - Annulus extrude] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 1 - Annulus extrude] {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.1 and abs(bb.zlen - height) < 0.1 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Annulus extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Create a solid disk at the bottom (Z=0) to close the cylinder ---
        # The annulus bottom face is at Z=0. We create a disk of outer_radius at Z=0
        # and union it with the annulus to close the bottom.
        bottom_cap = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(0.01)   # very thin disk — we'll use a proper thickness
        )
    
        # Actually, let's make the bottom cap a proper disk with minimal thickness
        # to close the bottom. We'll use a thin disk (1mm) fused at the bottom.
        # Better approach: create a disk at Z=0 with the same outer radius, thickness = wall_thickness
        # But the prompt says "create a circle at the bottom to close it" — so a flat cap.
        # We'll make it 1mm thick sitting at the bottom (z = -1 to 0) or just at z=0 plane.
        # Let's place it flush: a disk from z=0 downward by 1mm (or just at z=0 as a face).
        # The cleanest approach: union a thin solid disk at the bottom.
    
        # Re-approach: make the bottom cap as a disk at Z=0, extruded downward 1mm
        # so it sits flush with the annulus bottom.
        bottom_cap = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(1.0, combine=False)   # 1mm thick cap, separate solid
        )
    
        # --- Debug: Step 2 (cap alone) ---
        bb_cap = bottom_cap.val().BoundingBox()
        print(f"\n[Step 2 - Bottom cap] BoundingBox: x={bb_cap.xlen:.2f}, y={bb_cap.ylen:.2f}, z={bb_cap.zlen:.2f}")
        cap_vol = bottom_cap.val().Volume()
        expected_cap_vol = math.pi * outer_radius**2 * 1.0
        print(f"[Step 2 - Bottom cap] Volume: {cap_vol:.2f}, Expected: {expected_cap_vol:.2f}")
        print(f"[Step 2 - Bottom cap] {'PASS' if abs(cap_vol - expected_cap_vol) / expected_cap_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Union the annulus tube with the bottom cap ---
        # The annulus sits from z=0 to z=height.
        # The cap sits from z=0 to z=1 (inside the annulus bottom).
        # We need to move the cap to z=-1 so it sits below, OR just union them as-is
        # since the cap at z=0..1 will fill the bottom opening.
        # Actually the annulus inner hole goes from z=0 to z=height.
        # The cap at z=0..1 will fill the bottom 1mm of the inner hole — that closes the bottom.
    
        result = annulus.union(bottom_cap)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 3 - Union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        vol = result.val().Volume()
        # Volume = annulus tube + cap disk (cap fills the inner hole at bottom)
        annulus_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        cap_vol_inner = math.pi * inner_radius**2 * 1.0   # inner part of cap
        cap_vol_outer = math.pi * outer_radius**2 * 1.0   # full cap
        # The cap overlaps with the annulus walls (outer_r^2 - inner_r^2)*1mm
        # Net new volume from cap = pi * inner_r^2 * 1mm
        expected_total = annulus_vol + math.pi * inner_radius**2 * 1.0
        print(f"[Step 3 - Union] Volume: {vol:.2f}, Expected ~{expected_total:.2f}")
        face_count = result.faces().size()
        print(f"[Step 3 - Union] Face count: {face_count}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Union] Cylindrical faces: {cyl_faces} (expected: 2 — outer and inner)")
        print(f"[Step 3 - Union] Z range: {bb.zmin:.2f} to {bb.zmax:.2f} (expected: 0 to {height:.2f})")
        print(f"[Step 3 - Union] {'PASS' if abs(bb.zmax - height) < 0.1 and abs(bb.xlen - 2*outer_radius) < 0.1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5  # tolerance for volume checks
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - 2*outer_radius) < 0.1, \
            f"X extent: expected {2*outer_radius}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - 2*outer_radius) < 0.1, \
            f"Y extent: expected {2*outer_radius}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < 0.1, \
            f"Z extent: expected {height}, got {bb_final.zlen}"
        assert abs(bb_final.zmin) < 0.1, \
            f"Z min: expected 0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - height) < 0.1, \
            f"Z max: expected {height}, got {bb_final.zmax}"
    
        # Volume check: annulus tube + inner disk cap (1mm thick)
        final_vol = result.val().Volume()
        annulus_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        cap_fill_vol = math.pi * inner_radius**2 * 1.0
        expected_final_vol = annulus_vol + cap_fill_vol
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.02, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {final_vol:.2f}"
    
        # Cylindrical faces: outer cylinder + inner cylinder (partial, only above cap)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, \
            f"Expected at least 2 cylindrical faces (outer + inner), got {cyl_count}"
    
        # The bottom should be closed — check that a point at center bottom is on the surface
        # The inner hole at z=0 should be filled by the cap
        # Check: a point just inside the inner radius at z=0.5 should be inside the solid
        center_bottom_inside = result.val().isInside((0, 0, 0.5))
        assert center_bottom_inside, \
            "Bottom cap should close the inner hole — point (0,0,0.5) should be inside solid"
    
        # The inner hole above the cap should be hollow
        center_top_inside = result.val().isInside((0, 0, height - 1.0))
        assert not center_top_inside, \
            "Above the cap, the inner hole should be hollow — point at center top should be outside"
    
        print("\n[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520675/gpt_generated.stl')
