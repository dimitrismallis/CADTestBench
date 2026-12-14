import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 20.0   # mm
        inner_radius = 5.0    # mm (small inner radius)
        height       = 150.0  # mm (long cylinder)
    
        # --- Step 1: Create the outer solid cylinder ---
        outer = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = outer.val().BoundingBox()
        vol_outer = outer.val().Volume()
        expected_vol_outer = math.pi * outer_radius**2 * height
        face_count = outer.faces().size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={height:.2f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol_outer:.4f}, Expected: {expected_vol_outer:.4f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Outer Cylinder] BBox PASS" if (
            abs(bb.xlen - 2*outer_radius) < 0.1 and
            abs(bb.ylen - 2*outer_radius) < 0.1 and
            abs(bb.zlen - height) < 0.1
        ) else "[Step 1 - Outer Cylinder] BBox MISMATCH")
        print(f"[Step 1 - Outer Cylinder] Volume {'PASS' if abs(vol_outer - expected_vol_outer) < 1.0 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Faces {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # --- Step 2: Cut the inner hollow cylinder through the center ---
        # Use cutBlind from the top face, cutting the full height
        result = (
            outer
            .faces(">Z").workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol_hollow = result.val().Volume()
        expected_vol_hollow = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count2 = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Hollow Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hollow Cylinder] Expected BBox: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={height:.2f}")
        print(f"[Step 2 - Hollow Cylinder] Volume: {vol_hollow:.4f}, Expected: {expected_vol_hollow:.4f}")
        print(f"[Step 2 - Hollow Cylinder] Total faces: {face_count2} (expected 4: top annulus, bottom annulus, outer curved, inner curved)")
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces: {cyl_faces} (expected 2: outer + inner)")
        print(f"[Step 2 - Hollow Cylinder] BBox {'PASS' if abs(bb2.xlen - 2*outer_radius) < 0.1 and abs(bb2.ylen - 2*outer_radius) < 0.1 and abs(bb2.zlen - height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Volume {'PASS' if abs(vol_hollow - expected_vol_hollow) < 1.0 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Total faces {'PASS' if face_count2 == 4 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # --- Step 3: Verify inner hole exists by checking a point inside the hollow ---
        solid = result.val()
        # Point at center of the cylinder (inside the hollow) — should NOT be inside the solid
        point_in_hollow = (0.0, 0.0, 0.0)
        # Point in the wall material — should be inside the solid
        point_in_wall   = (outer_radius * 0.75, 0.0, 0.0)  # halfway through the wall
        is_hollow_empty = not solid.isInside(point_in_hollow)
        is_wall_solid   = solid.isInside(point_in_wall)
        print(f"\n[Step 3 - Geometry Check] Point at center {point_in_hollow} inside solid: {solid.isInside(point_in_hollow)} (expected False — hollow)")
        print(f"[Step 3 - Geometry Check] Point in wall {point_in_wall} inside solid: {is_wall_solid} (expected True — solid wall)")
        print(f"[Step 3 - Geometry Check] Hollow empty: {'PASS' if is_hollow_empty else 'MISMATCH'}")
        print(f"[Step 3 - Geometry Check] Wall solid:   {'PASS' if is_wall_solid else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5   # mm tolerance for dimensions
        VOL_TOL_FRAC = 0.01  # 1% volume tolerance
    
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        expected_vol_final = math.pi * (outer_radius**2 - inner_radius**2) * height
    
        # Bounding box checks
        assert abs(bb_final.xlen - 2*outer_radius) < TOL, \
            f"X extent: expected {2*outer_radius:.2f}, got {bb_final.xlen:.2f}"
        assert abs(bb_final.ylen - 2*outer_radius) < TOL, \
            f"Y extent: expected {2*outer_radius:.2f}, got {bb_final.ylen:.2f}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z extent (height): expected {height:.2f}, got {bb_final.zlen:.2f}"
    
        # Volume check
        assert abs(vol_final - expected_vol_final) / expected_vol_final < VOL_TOL_FRAC, \
            f"Volume: expected {expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # Face count: 4 faces (top annulus, bottom annulus, outer curved surface, inner curved surface)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical face count: 2 (outer + inner)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Hollow check: center of cylinder should be empty
        assert not result.val().isInside((0.0, 0.0, 0.0)), \
            "Center point (0,0,0) should be inside the hollow, not the solid material"
    
        # Wall check: a point in the wall should be inside the solid
        assert result.val().isInside((outer_radius * 0.75, 0.0, 0.0)), \
            f"Point in wall ({outer_radius*0.75:.1f}, 0, 0) should be inside the solid material"
    
        # Height-to-diameter ratio confirms it is "long"
        aspect_ratio = height / (2 * outer_radius)
        assert aspect_ratio >= 3.0, \
            f"Aspect ratio (height/diameter) should be >= 3 for a 'long' cylinder, got {aspect_ratio:.2f}"
    
        # Inner radius is "small" relative to outer
        radius_ratio = inner_radius / outer_radius
        assert radius_ratio <= 0.4, \
            f"Inner/outer radius ratio should be <= 0.4 for 'small inner radius', got {radius_ratio:.2f}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] Hollow cylinder: outer_r={outer_radius}, inner_r={inner_radius}, height={height}")
        print(f"[Final Verification] Aspect ratio (height/diameter): {aspect_ratio:.2f}")
        print(f"[Final Verification] Radius ratio (inner/outer): {radius_ratio:.2f}")
        print(f"[Final Verification] Volume: {vol_final:.2f} mm³")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00004596/gpt_generated.stl')
