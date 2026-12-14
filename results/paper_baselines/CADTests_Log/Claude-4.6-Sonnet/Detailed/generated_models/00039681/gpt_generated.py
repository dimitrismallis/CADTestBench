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
        outer_diameter = 1.0
        outer_radius   = outer_diameter / 2.0  # 0.5
    
        # Section 1 (bottom)
        h1             = 0.242143
        inner_d1       = 0.332143
        inner_r1       = inner_d1 / 2.0  # 0.166071
    
        # Section 2 (top)
        h2             = 0.321568
        inner_d2       = 0.728571
        inner_r2       = inner_d2 / 2.0  # 0.364286
    
        total_height   = h1 + h2  # 0.563711
    
        print(f"[Params] outer_radius={outer_radius:.6f}")
        print(f"[Params] Section1: h={h1:.6f}, inner_r={inner_r1:.6f}")
        print(f"[Params] Section2: h={h2:.6f}, inner_r={inner_r2:.6f}")
        print(f"[Params] Total height expected: {total_height:.6f}")
    
        # --- Step 1: Bottom section — annular cross-section, extrude h1 ---
        # Draw outer circle, then subtract inner circle to form annulus, then extrude
        section1 = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_r1)
            .extrude(h1)
        )
    
        # --- Debug: Step 1 ---
        bb1 = section1.val().BoundingBox()
        vol1_solid = math.pi * (outer_radius**2) * h1
        vol1_hole  = math.pi * (inner_r1**2) * h1
        vol1_expected = vol1_solid - vol1_hole
        vol1_actual   = section1.val().Volume()
        print(f"\n[Step 1 - Bottom section] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Bottom section] Expected bbox: x≈{outer_diameter:.4f}, y≈{outer_diameter:.4f}, z≈{h1:.6f}")
        print(f"[Step 1 - Bottom section] Volume actual={vol1_actual:.6f}, expected≈{vol1_expected:.6f}")
        print(f"[Step 1 - Bottom section] Faces: {section1.faces().size()}")
        print(f"[Step 1 - Bottom section] Cylindrical faces: {section1.faces('%Cylinder').size()} (expected 2: outer+inner)")
        print(f"[Step 1 - Bottom section] Z range: zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f}")
        print(f"[Step 1 - Bottom section] {'PASS' if abs(bb1.zlen - h1) < 0.001 and abs(vol1_actual - vol1_expected) / vol1_expected < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Top section — annular cross-section with larger hole, extrude h2 ---
        # Work from the top face of section1
        section2 = (
            section1
            .faces(">Z")
            .workplane()
            .circle(outer_radius)
            .circle(inner_r2)
            .extrude(h2)
        )
    
        # --- Debug: Step 2 ---
        bb2 = section2.val().BoundingBox()
        vol2_solid    = math.pi * (outer_radius**2) * h2
        vol2_hole     = math.pi * (inner_r2**2) * h2
        vol2_expected = vol2_solid - vol2_hole
        vol_total_expected = vol1_expected + vol2_expected
        vol2_actual   = section2.val().Volume()
        print(f"\n[Step 2 - Top section] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Top section] Expected bbox: x≈{outer_diameter:.4f}, y≈{outer_diameter:.4f}, z≈{total_height:.6f}")
        print(f"[Step 2 - Top section] Volume actual={vol2_actual:.6f}, expected≈{vol_total_expected:.6f}")
        print(f"[Step 2 - Top section] Faces: {section2.faces().size()}")
        print(f"[Step 2 - Top section] Cylindrical faces: {section2.faces('%Cylinder').size()} (expected 3: outer + 2 inner)")
        print(f"[Step 2 - Top section] Z range: zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - Top section] {'PASS' if abs(bb2.zlen - total_height) < 0.001 else 'MISMATCH: total height wrong'}")
    
        result = section2
    
        # --- Debug: Final geometry summary ---
        bb_final = result.val().BoundingBox()
        print(f"\n[Final] BoundingBox: x={bb_final.xlen:.6f}, y={bb_final.ylen:.6f}, z={bb_final.zlen:.6f}")
        print(f"[Final] Volume: {result.val().Volume():.6f}")
        print(f"[Final] Expected volume: {vol_total_expected:.6f}")
        print(f"[Final] Total faces: {result.faces().size()}")
        print(f"[Final] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Final] Planar faces: {result.faces('%Plane').size()}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - outer_diameter) < TOL, \
            f"X extent: expected {outer_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - outer_diameter) < TOL, \
            f"Y extent: expected {outer_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - total_height) < TOL, \
            f"Total height: expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # Z range starts at 0
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - total_height) < TOL, \
            f"Z max: expected {total_height:.6f}, got {bb.zmax:.6f}"
    
        # Volume check (within 1%)
        vol_actual = result.val().Volume()
        assert abs(vol_actual - vol_total_expected) / vol_total_expected < 0.01, \
            f"Volume: expected ~{vol_total_expected:.6f}, got {vol_actual:.6f}"
    
        # Cylindrical faces: outer wall (1) + inner wall section1 (1) + inner wall section2 (1) = 3
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 3, \
            f"Cylindrical faces: expected 3 (outer + 2 inner), got {cyl_faces}"
    
        # Planar faces: bottom (1) + top (1) + annular step ring (1) = 3
        planar_faces = result.faces('%Plane').size()
        assert planar_faces == 3, \
            f"Planar faces: expected 3 (bottom + step + top), got {planar_faces}"
    
        # Verify hole presence: a point inside the small hole (section 1) should be outside the solid
        # Center of section1 hole at z = h1/2
        pt_in_hole1 = cq.Vector(0, 0, h1 / 2.0)
        assert not result.val().isInside(pt_in_hole1), \
            f"Point {pt_in_hole1} should be inside the hole (outside solid) for section 1"
    
        # A point inside the large hole (section 2) should also be outside the solid
        pt_in_hole2 = cq.Vector(0, 0, h1 + h2 / 2.0)
        assert not result.val().isInside(pt_in_hole2), \
            f"Point {pt_in_hole2} should be inside the hole (outside solid) for section 2"
    
        # A point in the wall of section 1 (between inner_r1 and outer_radius) should be inside
        pt_in_wall1 = cq.Vector((inner_r1 + outer_radius) / 2.0, 0, h1 / 2.0)
        assert result.val().isInside(pt_in_wall1), \
            f"Point {pt_in_wall1} should be inside the wall of section 1"
    
        # A point in the wall of section 2 (between inner_r2 and outer_radius) should be inside
        pt_in_wall2 = cq.Vector((inner_r2 + outer_radius) / 2.0, 0, h1 + h2 / 2.0)
        assert result.val().isInside(pt_in_wall2), \
            f"Point {pt_in_wall2} should be inside the wall of section 2"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00039681/gpt_generated.stl')
