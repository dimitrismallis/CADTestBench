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
        cyl_radius = 5.0        # cylinder radius (diameter = 10mm)
        cyl_height = 100.0      # cylinder height (long and thin, aspect ratio 10:1)
        hole_diameter = 8.0     # hole diameter (slightly smaller than cylinder diameter 10mm)
        hole_radius = hole_diameter / 2.0
    
        # Hole positions along Z axis (cylinder centered at origin, z from -50 to +50)
        # Top hole: near top of cylinder, farther from center
        top_hole_z = 40.0       # |z|=40 => 10mm from top end
    
        # Bottom holes: near bottom, slightly closer to center than top hole
        bottom_hole_z1 = -33.0  # |z|=33 < 40, closer to center
        bottom_hole_z2 = -38.0  # |z|=38 < 40, closer to center
    
        # --- Step 1: Create the base cylinder ---
        # Cylinder centered at origin, axis along Z
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base Cylinder] Faces: {result.faces().size()} (expected: 3 for cylinder)")
        bb_ok = abs(bb.xlen - 2*cyl_radius) < 0.01 and abs(bb.ylen - 2*cyl_radius) < 0.01 and abs(bb.zlen - cyl_height) < 0.01
        print(f"[Step 1 - Base Cylinder] {'PASS' if bb_ok else 'MISMATCH: dimensions wrong'}")
    
        cyl_vol = result.val().Volume()  # store actual cylinder volume
    
        # --- Step 2: Drill top hole (near top of cylinder) ---
        # Holes are drilled perpendicular to Z axis (through the curved side of the cylinder)
        # Using YZ plane (normal = X), transformed to correct Z height
        # cutThruAll() cuts in the X direction through the cylinder
        result = (
            result
            .copyWorkplane(cq.Workplane("YZ"))
            .transformed(offset=cq.Vector(0, top_hole_z, 0))
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol_after_top = result.val().Volume()
        print(f"\n[Step 2 - Top Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Top Hole] Volume after top hole: {vol_after_top:.2f} (should be less than {cyl_vol:.2f})")
        cyl_faces_2 = result.faces('%Cylinder').size()
        planar_faces_2 = result.faces('%Plane').size()
        print(f"[Step 2 - Top Hole] Cylindrical faces: {cyl_faces_2} (expected: 2)")
        print(f"[Step 2 - Top Hole] Planar faces: {planar_faces_2} (holes through curved surface = no new flat faces, expect 2)")
        print(f"[Step 2 - Top Hole] Volume reduced: {cyl_vol - vol_after_top:.2f}")
        print(f"[Step 2 - Top Hole] {'PASS' if cyl_faces_2 == 2 and vol_after_top < cyl_vol else 'MISMATCH'}")
    
        # --- Step 3a: Drill first bottom hole ---
        result = (
            result
            .copyWorkplane(cq.Workplane("YZ"))
            .transformed(offset=cq.Vector(0, bottom_hole_z1, 0))
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 3a ---
        vol_3a = result.val().Volume()
        cyl_faces_3a = result.faces('%Cylinder').size()
        print(f"\n[Step 3a - Bottom Hole 1] Volume: {vol_3a:.2f} (reduced by {vol_after_top - vol_3a:.2f})")
        print(f"[Step 3a - Bottom Hole 1] Cylindrical faces: {cyl_faces_3a} (expected: 3)")
        print(f"[Step 3a - Bottom Hole 1] {'PASS' if cyl_faces_3a == 3 and vol_3a < vol_after_top else 'MISMATCH'}")
    
        # --- Step 3b: Drill second bottom hole ---
        result = (
            result
            .copyWorkplane(cq.Workplane("YZ"))
            .transformed(offset=cq.Vector(0, bottom_hole_z2, 0))
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 3b ---
        vol_3b = result.val().Volume()
        cyl_faces_3b = result.faces('%Cylinder').size()
        planar_faces_final = result.faces('%Plane').size()
        print(f"\n[Step 3b - Bottom Hole 2] Volume: {vol_3b:.2f} (reduced by {vol_3a - vol_3b:.2f})")
        print(f"[Step 3b - Bottom Hole 2] Cylindrical faces: {cyl_faces_3b} (expected: 4)")
        print(f"[Step 3b - Bottom Hole 2] Planar faces: {planar_faces_final} (expect 2: top+bottom end caps only)")
        print(f"[Step 3b - Bottom Hole 2] {'PASS' if cyl_faces_3b == 4 and vol_3b < vol_3a else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        actual_vol = result.val().Volume()
        solid = result.val()
    
        print(f"\n[Final] Volume: {actual_vol:.2f}")
        print(f"[Final] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Final] Planar faces: {result.faces('%Plane').size()}")
        print(f"[Final] Total faces: {result.faces().size()}")
    
        # --- Bounding box: cylinder dimensions unchanged ---
        assert abs(bb.xlen - 2*cyl_radius) < 0.1, \
            f"X extent: expected {2*cyl_radius:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ylen - 2*cyl_radius) < 0.1, \
            f"Y extent: expected {2*cyl_radius:.2f}, got {bb.ylen:.2f}"
        assert abs(bb.zlen - cyl_height) < 0.1, \
            f"Z extent: expected {cyl_height:.2f}, got {bb.zlen:.2f}"
    
        # --- Volume: must be less than full cylinder, and greater than zero ---
        assert actual_vol < cyl_vol, \
            f"Volume should be less than full cylinder {cyl_vol:.2f}, got {actual_vol:.2f}"
        assert actual_vol > 0, \
            f"Volume should be positive, got {actual_vol:.2f}"
        # Each hole removes at most π*r²*2R = π*16*10 ≈ 502.65 of material
        # So minimum volume after 3 holes > cyl_vol - 3*502.65
        min_expected_vol = cyl_vol - 3 * math.pi * hole_radius**2 * (2 * cyl_radius)
        assert actual_vol > min_expected_vol * 0.9, \
            f"Volume too low: expected > {min_expected_vol*0.9:.2f}, got {actual_vol:.2f}"
    
        # --- Cylindrical faces: 1 outer cylinder body + 3 hole inner surfaces = 4 ---
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 4, \
            f"Cylindrical faces: expected 4, got {cyl_faces}"
    
        # --- Planar faces: only the 2 flat end caps (top and bottom of cylinder) ---
        # Holes drilled through the curved side do NOT produce flat entry/exit faces
        planar_faces = result.faces('%Plane').size()
        assert planar_faces == 2, \
            f"Planar faces: expected 2 (top+bottom end caps only), got {planar_faces}"
    
        # --- Verify hole centers are empty (not inside solid) ---
        assert not solid.isInside((0, 0, top_hole_z)), \
            f"Top hole center at z={top_hole_z} should be empty space"
        assert not solid.isInside((0, 0, bottom_hole_z1)), \
            f"Bottom hole 1 center at z={bottom_hole_z1} should be empty space"
        assert not solid.isInside((0, 0, bottom_hole_z2)), \
            f"Bottom hole 2 center at z={bottom_hole_z2} should be empty space"
    
        # --- Verify cylinder body is solid at mid-height ---
        assert solid.isInside((0, 0, 0)), \
            f"Cylinder body center (0,0,0) should be solid material"
    
        # --- Verify a point near the cylinder surface (but inside) is solid ---
        assert solid.isInside((0, cyl_radius * 0.5, 0)), \
            f"Point inside cylinder at mid-height should be solid"
    
        # --- Verify top hole is farther from center than both bottom holes ---
        assert abs(top_hole_z) > abs(bottom_hole_z1), \
            f"Top hole |z|={abs(top_hole_z)} should be > bottom hole 1 |z|={abs(bottom_hole_z1)}"
        assert abs(top_hole_z) > abs(bottom_hole_z2), \
            f"Top hole |z|={abs(top_hole_z)} should be > bottom hole 2 |z|={abs(bottom_hole_z2)}"
    
        # --- Verify bottom holes are below center (negative z) ---
        assert bottom_hole_z1 < 0, f"Bottom hole 1 should be below center (negative z)"
        assert bottom_hole_z2 < 0, f"Bottom hole 2 should be below center (negative z)"
    
        # --- Verify top hole is near the top (positive z, close to +50) ---
        assert top_hole_z > 0, f"Top hole should be above center (positive z)"
        assert top_hole_z > cyl_height * 0.3, \
            f"Top hole should be in upper portion of cylinder, z={top_hole_z}"
    
        print("\n[Final] All assertions PASSED!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521230/gpt_generated.stl')
