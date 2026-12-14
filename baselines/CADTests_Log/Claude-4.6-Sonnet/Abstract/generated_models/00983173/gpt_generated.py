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
        plate_size   = 60.0   # square side length
        plate_thick  = 5.0    # plate extrusion thickness
        hole_diam    = 4.0    # corner hole diameter
        hole_offset  = 22.0   # distance from center to hole center (x and y)
        cyl_outer_d  = 20.0   # hollow cylinder outer diameter
        cyl_inner_d  = 12.0   # hollow cylinder inner diameter
        cyl_height   = 20.0   # cylinder height (extends through plate)
    
        # --- Step 1: Base square plate ---
        plate = cq.Workplane("XY").box(plate_size, plate_size, plate_thick)
    
        # --- Debug: Step 1 ---
        bb = plate.val().BoundingBox()
        vol = plate.val().Volume()
        expected_vol = plate_size * plate_size * plate_thick
        print(f"[Step 1 - Plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Plate] Expected: {plate_size} x {plate_size} x {plate_thick}")
        print(f"[Step 1 - Plate] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Plate] Faces: {plate.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Plate] {'PASS' if abs(bb.xlen - plate_size) < 0.01 and abs(bb.ylen - plate_size) < 0.01 and abs(bb.zlen - plate_thick) < 0.01 else 'MISMATCH: plate dimensions wrong'}")
    
        # --- Step 2: Four corner through-holes ---
        plate_with_holes = (
            plate
            .faces(">Z").workplane()
            .rect(hole_offset * 2, hole_offset * 2, forConstruction=True)
            .vertices()
            .hole(hole_diam)
        )
    
        # --- Debug: Step 2 ---
        bb2 = plate_with_holes.val().BoundingBox()
        vol2 = plate_with_holes.val().Volume()
        hole_vol_each = math.pi * (hole_diam / 2) ** 2 * plate_thick
        expected_vol2 = expected_vol - 4 * hole_vol_each
        cyl_faces2 = plate_with_holes.faces("%Cylinder").size()
        print(f"[Step 2 - Corner Holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Corner Holes] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Corner Holes] Cylindrical faces: {cyl_faces2} (expected 4)")
        print(f"[Step 2 - Corner Holes] {'PASS' if cyl_faces2 == 4 else 'MISMATCH: expected 4 cylindrical faces for 4 holes'}")
    
        # --- Step 3: Create hollow cylinder (tube) centered at origin ---
        # Outer cylinder
        outer_cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_outer_d / 2)
        # Inner cylinder (to subtract)
        inner_cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_inner_d / 2)
        # Hollow cylinder = outer minus inner
        hollow_cyl = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = hollow_cyl.val().BoundingBox()
        vol3 = hollow_cyl.val().Volume()
        expected_vol3 = math.pi * ((cyl_outer_d / 2) ** 2 - (cyl_inner_d / 2) ** 2) * cyl_height
        cyl_faces3 = hollow_cyl.faces("%Cylinder").size()
        print(f"[Step 3 - Hollow Cylinder] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Hollow Cylinder] Expected: {cyl_outer_d} x {cyl_outer_d} x {cyl_height}")
        print(f"[Step 3 - Hollow Cylinder] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Hollow Cylinder] Cylindrical faces: {cyl_faces3} (expected 2: outer + inner)")
        print(f"[Step 3 - Hollow Cylinder] {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.01 else 'MISMATCH: hollow cylinder volume wrong'}")
    
        # --- Step 4: Union plate-with-holes and hollow cylinder ---
        # Both are centered at origin; cylinder extends ±10mm in Z, plate is ±2.5mm in Z
        # The cylinder intersects/passes through the plate
        result = plate_with_holes.union(hollow_cyl)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        # Volume = plate_vol - 4*hole_vol + hollow_cyl_vol - intersection_vol
        # Intersection: annular region within plate thickness
        annular_area = math.pi * ((cyl_outer_d / 2) ** 2 - (cyl_inner_d / 2) ** 2)
        intersection_vol = annular_area * plate_thick
        expected_vol4 = expected_vol2 + expected_vol3 - intersection_vol
        cyl_faces4 = result.faces("%Cylinder").size()
        print(f"[Step 4 - Union] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union] Volume: {vol4:.2f}, Expected approx: {expected_vol4:.2f}")
        print(f"[Step 4 - Union] Expected Z span: {cyl_height:.2f} (cylinder dominates)")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Cylindrical faces: {cyl_faces4}")
        z_ok = abs(bb4.zlen - cyl_height) < 0.1
        print(f"[Step 4 - Union] Z extent {'PASS' if z_ok else 'MISMATCH'}: got {bb4.zlen:.2f}, expected {cyl_height:.2f}")
    
        # --- Debug: Point containment checks ---
        # The plate is solid from Z=-2.5 to Z=+2.5, filling the bore in that range
        # The bore is only empty OUTSIDE the plate Z range
        bore_above_plate = result.val().isInside((0, 0, 8))   # inside bore, above plate
        bore_below_plate = result.val().isInside((0, 0, -8))  # inside bore, below plate
        plate_center     = result.val().isInside((0, 0, 0))   # plate fills bore here
        outer_wall       = result.val().isInside((cyl_outer_d / 2 - 1, 0, 0))  # on outer wall
        plate_arm        = result.val().isInside((25, 0, 0))  # plate arm outside cylinder
        print(f"[Step 4 - Points] bore above plate (0,0,8): inside={bore_above_plate} (expected False - hollow)")
        print(f"[Step 4 - Points] bore below plate (0,0,-8): inside={bore_below_plate} (expected False - hollow)")
        print(f"[Step 4 - Points] plate center (0,0,0): inside={plate_center} (expected True - plate fills bore)")
        print(f"[Step 4 - Points] outer wall ({cyl_outer_d/2-1:.1f},0,0): inside={outer_wall} (expected True)")
        print(f"[Step 4 - Points] plate arm (25,0,0): inside={plate_arm} (expected True)")
    
        # --- Final object verification ---
        # Bounding box: XY should be plate_size (60), Z should be cyl_height (20)
        assert abs(bb4.xlen - plate_size) < 0.1, \
            f"X extent: expected {plate_size}, got {bb4.xlen:.4f}"
        assert abs(bb4.ylen - plate_size) < 0.1, \
            f"Y extent: expected {plate_size}, got {bb4.ylen:.4f}"
        assert abs(bb4.zlen - cyl_height) < 0.1, \
            f"Z extent: expected {cyl_height}, got {bb4.zlen:.4f}"
    
        # Volume check (within 2% tolerance)
        vol_ratio = abs(vol4 - expected_vol4) / expected_vol4
        assert vol_ratio < 0.02, \
            f"Volume: expected ~{expected_vol4:.2f}, got {vol4:.2f}, ratio={vol_ratio:.4f}"
    
        # Cylindrical faces: at least 4 (corner holes + cylinder walls)
        assert cyl_faces4 >= 4, \
            f"Cylindrical faces: expected at least 4, got {cyl_faces4}"
    
        # Center of mass should be near origin (symmetric object)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 0.5, f"Center of mass X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < 0.5, f"Center of mass Y: expected ~0, got {com.y:.4f}"
        assert abs(com.z) < 0.5, f"Center of mass Z: expected ~0, got {com.z:.4f}"
    
        # The hollow bore is empty ABOVE and BELOW the plate (outside plate Z range)
        assert not bore_above_plate, \
            f"Point (0,0,8) should be in hollow bore (empty), but isInside={bore_above_plate}"
        assert not bore_below_plate, \
            f"Point (0,0,-8) should be in hollow bore (empty), but isInside={bore_below_plate}"
    
        # The plate fills the bore at Z=0 (plate is solid box, fills the inner cylinder region)
        assert plate_center, \
            f"Point (0,0,0) should be inside solid (plate fills bore), but isInside={plate_center}"
    
        # A point on the outer cylinder wall should be inside solid
        assert outer_wall, \
            f"Point on outer cylinder wall should be inside solid, got {outer_wall}"
    
        # A point on the plate arm (outside cylinder) should be inside solid
        assert plate_arm, \
            f"Point on plate arm (25,0,0) should be inside solid, got {plate_arm}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00983173/gpt_generated.stl')
