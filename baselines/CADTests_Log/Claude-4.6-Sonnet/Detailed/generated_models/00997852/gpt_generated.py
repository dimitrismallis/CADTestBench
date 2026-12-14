import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Base box
        base_length = 1.5
        base_width  = 0.153061
        base_height = 0.918367
    
        # Upper tier
        tier_length  = 1.43878
        tier_width   = base_width   # same width as base (Y direction)
        tier_extrude = 0.229592
    
        # The sketch "height" 0.841837 — interpret as the Y dimension of the upper sketch
        # But since base_width=0.153061 < 0.841837, we keep tier_width = base_width
        # to maintain "smaller rectangle on top" semantics.
        # (0.841837 likely refers to the sketch height in a 2D sense, not the 3D Y extent)
    
        # --- Step 1: Base box ---
        # Centered at origin: X in [-0.75, 0.75], Y in [-0.076530, 0.076530], Z in [-0.459183, 0.459183]
        result = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_length * base_width * base_height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={base_length:.6f}, y={base_width:.6f}, z={base_height:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - base_length) < 0.001 and abs(bb.ylen - base_width) < 0.001 and abs(bb.zlen - base_height) < 0.001 else 'MISMATCH: base box dimensions wrong'}")
    
        # --- Step 2: Upper tier box on top of base ---
        # The top face of the base is at Z = base_height/2 = 0.459183
        # We extrude upward by tier_extrude = 0.229592
        # The upper tier is centered in XY, so it sits centered on the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(tier_length, tier_width)
            .extrude(tier_extrude)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        total_height = base_height + tier_extrude
        vol2 = result.val().Volume()
        expected_vol2 = expected_vol + tier_length * tier_width * tier_extrude
        print(f"\n[Step 2 - Upper tier] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Upper tier] Expected:    x={base_length:.6f}, y={base_width:.6f}, z={total_height:.6f}")
        print(f"[Step 2 - Upper tier] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Upper tier] Faces: {result.faces().size()}")
        # Tiered shape: base box (6 faces) + upper box (6 faces) - 2 shared faces + step faces
        # Actually: base top face is partially covered, so we get step faces
        # Expected faces for a simple centered tier: 6 (base) + 6 (tier) - 2 (shared top/bottom) + 4 (step ledges) = 14
        # But since tier is centered and smaller in X only (same Y), we get 2 step ledges in X direction
        # Faces: bottom(1) + 4 sides of base + 2 step ledges (X) + 4 sides of tier + top(1) = 12? Let's see.
        print(f"[Step 2 - Upper tier] {'PASS' if abs(bb2.xlen - base_length) < 0.001 and abs(bb2.zlen - total_height) < 0.001 else 'MISMATCH: tiered box dimensions wrong'}")
    
        # --- Debug: Check Z extents ---
        print(f"\n[Step 2 - Z extents] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - Z extents] Expected zmin={-base_height/2:.6f}, zmax={base_height/2 + tier_extrude:.6f}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Overall bounding box
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - base_width) < TOL, \
            f"Y width: expected {base_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - (base_height + tier_extrude)) < TOL, \
            f"Z total height: expected {base_height + tier_extrude}, got {bb_final.zlen}"
    
        # Z extents: centered base means zmin = -base_height/2, zmax = base_height/2 + tier_extrude
        assert abs(bb_final.zmin - (-base_height / 2)) < TOL, \
            f"Z min: expected {-base_height/2:.6f}, got {bb_final.zmin:.6f}"
        assert abs(bb_final.zmax - (base_height / 2 + tier_extrude)) < TOL, \
            f"Z max: expected {base_height/2 + tier_extrude:.6f}, got {bb_final.zmax:.6f}"
    
        # X extents: centered, so xmin = -base_length/2, xmax = base_length/2
        assert abs(bb_final.xmin - (-base_length / 2)) < TOL, \
            f"X min: expected {-base_length/2:.6f}, got {bb_final.xmin:.6f}"
        assert abs(bb_final.xmax - (base_length / 2)) < TOL, \
            f"X max: expected {base_length/2:.6f}, got {bb_final.xmax:.6f}"
    
        # Volume: base + upper tier
        expected_total_vol = (base_length * base_width * base_height) + (tier_length * tier_width * tier_extrude)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected {expected_total_vol:.6f}, got {actual_vol:.6f}"
    
        # The upper tier is smaller in X than the base → step ledges exist
        # Upper tier top face should be at zmax
        top_faces = result.faces(">Z")
        assert top_faces.size() == 1, \
            f"Top face count: expected 1, got {top_faces.size()}"
    
        # Bottom face at zmin
        bot_faces = result.faces("<Z")
        assert bot_faces.size() == 1, \
            f"Bottom face count: expected 1, got {bot_faces.size()}"
    
        # The tiered shape should have more than 6 faces (it's not a simple box)
        total_faces = result.faces().size()
        assert total_faces > 6, \
            f"Face count: expected > 6 for tiered shape, got {total_faces}"
    
        # Planar faces only (no cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Center of mass should be near X=0, Y=0 (symmetric in XY)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.6f}"
    
        print(f"\n[Final verification] All assertions PASSED")
        print(f"[Final verification] Total faces: {total_faces}")
        print(f"[Final verification] Volume: {actual_vol:.6f}")
        print(f"[Final verification] BBox: {bb_final.xlen:.6f} x {bb_final.ylen:.6f} x {bb_final.zlen:.6f}")
        print(f"[Final verification] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997852/gpt_generated.stl')
