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
        plate_size = 1.3125       # inches, square side
        plate_height = 0.0625     # inches
        hole_dia = 0.05           # inches, corner hole diameter
        hole_radius = hole_dia / 2.0  # 0.025"
    
        # Corner hole positions: near corners, ~0.1" from each edge
        corner_offset = (plate_size / 2.0) - 0.1  # 0.55625" from center
    
        cyl_outer_dia = 1.0       # inches
        cyl_inner_dia = 0.9375    # inches
        cyl_height = 0.6875       # inches
    
        z_translate = 0.03125     # inches
    
        # After translation:
        # Plate spans z: 0.0 to 0.0625
        # Cylinder spans z: -0.3125 to 0.375
        # Bore is hollow above plate (z > 0.0625) and below plate (z < 0.0)
    
        # --- Step 1: Base square plate ---
        plate = cq.Workplane("XY").box(plate_size, plate_size, plate_height)
    
        # --- Debug: Step 1 ---
        bb = plate.val().BoundingBox()
        vol = plate.val().Volume()
        expected_vol = plate_size * plate_size * plate_height
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base plate] Expected: {plate_size} x {plate_size} x {plate_height}")
        print(f"[Step 1 - Base plate] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base plate] Faces: {plate.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_size) < 0.001 and abs(bb.ylen - plate_size) < 0.001 and abs(bb.zlen - plate_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Four corner holes through the plate ---
        corner_positions = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            ( corner_offset, -corner_offset),
            (-corner_offset, -corner_offset),
        ]
    
        plate_with_holes = (
            plate
            .faces(">Z").workplane()
            .pushPoints(corner_positions)
            .hole(hole_dia)
        )
    
        # --- Debug: Step 2 ---
        bb2 = plate_with_holes.val().BoundingBox()
        vol2 = plate_with_holes.val().Volume()
        hole_vol = 4 * math.pi * (hole_radius ** 2) * plate_height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces_step2 = plate_with_holes.faces("%Cylinder").size()
        print(f"[Step 2 - Corner holes] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Corner holes] Volume: {vol2:.6f} (expected ~{expected_vol2:.6f})")
        print(f"[Step 2 - Corner holes] Cylindrical faces: {cyl_faces_step2} (expected: 4)")
        print(f"[Step 2 - Corner holes] Corner hole positions: ±{corner_offset:.5f} in X and Y")
        print(f"[Step 2 - Corner holes] {'PASS' if cyl_faces_step2 == 4 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Step 3: Hollow cylinder ---
        # Outer cylinder centered at origin (symmetric about XY), height 0.6875"
        outer_cyl = (
            cq.Workplane("XY")
            .circle(cyl_outer_dia / 2.0)
            .extrude(cyl_height / 2.0, both=True)
        )
    
        # --- Debug: Step 3a - Outer cylinder ---
        bb3a = outer_cyl.val().BoundingBox()
        vol3a = outer_cyl.val().Volume()
        expected_vol3a = math.pi * (cyl_outer_dia / 2.0) ** 2 * cyl_height
        print(f"[Step 3a - Outer cyl] BoundingBox: x={bb3a.xlen:.5f}, y={bb3a.ylen:.5f}, z={bb3a.zlen:.5f}")
        print(f"[Step 3a - Outer cyl] Volume: {vol3a:.6f} (expected: {expected_vol3a:.6f})")
        print(f"[Step 3a - Outer cyl] {'PASS' if abs(bb3a.xlen - cyl_outer_dia) < 0.001 and abs(bb3a.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
    
        # Inner cylinder (to subtract)
        inner_cyl = (
            cq.Workplane("XY")
            .circle(cyl_inner_dia / 2.0)
            .extrude(cyl_height / 2.0, both=True)
        )
    
        # --- Debug: Step 3b - Inner cylinder ---
        bb3b = inner_cyl.val().BoundingBox()
        vol3b = inner_cyl.val().Volume()
        expected_vol3b = math.pi * (cyl_inner_dia / 2.0) ** 2 * cyl_height
        print(f"[Step 3b - Inner cyl] BoundingBox: x={bb3b.xlen:.5f}, y={bb3b.ylen:.5f}, z={bb3b.zlen:.5f}")
        print(f"[Step 3b - Inner cyl] Volume: {vol3b:.6f} (expected: {expected_vol3b:.6f})")
        print(f"[Step 3b - Inner cyl] {'PASS' if abs(bb3b.xlen - cyl_inner_dia) < 0.001 and abs(bb3b.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
    
        # Hollow cylinder = outer - inner
        hollow_cyl = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 3c - Hollow cylinder ---
        bb3c = hollow_cyl.val().BoundingBox()
        vol3c = hollow_cyl.val().Volume()
        wall_vol = math.pi * ((cyl_outer_dia / 2.0) ** 2 - (cyl_inner_dia / 2.0) ** 2) * cyl_height
        cyl_faces_hc = hollow_cyl.faces("%Cylinder").size()
        print(f"[Step 3c - Hollow cyl] BoundingBox: x={bb3c.xlen:.5f}, y={bb3c.ylen:.5f}, z={bb3c.zlen:.5f}")
        print(f"[Step 3c - Hollow cyl] Volume: {vol3c:.6f} (expected: {wall_vol:.6f})")
        print(f"[Step 3c - Hollow cyl] Cylindrical faces: {cyl_faces_hc} (actual, informational)")
        print(f"[Step 3c - Hollow cyl] {'PASS' if abs(vol3c - wall_vol) / wall_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Union plate (with holes) and hollow cylinder ---
        assembly = plate_with_holes.union(hollow_cyl)
    
        # --- Debug: Step 4 ---
        bb4 = assembly.val().BoundingBox()
        vol4 = assembly.val().Volume()
        overlap_vol = math.pi * ((cyl_outer_dia / 2.0) ** 2 - (cyl_inner_dia / 2.0) ** 2) * plate_height
        expected_vol4 = expected_vol - hole_vol + wall_vol - overlap_vol
        cyl_faces_asm = assembly.faces("%Cylinder").size()
        print(f"[Step 4 - Assembly] BoundingBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Assembly] Volume: {vol4:.6f} (expected ~{expected_vol4:.6f})")
        print(f"[Step 4 - Assembly] Z extent: {bb4.zmin:.5f} to {bb4.zmax:.5f} (expected: ~-0.34375 to ~0.34375)")
        print(f"[Step 4 - Assembly] Faces: {assembly.faces().size()}")
        print(f"[Step 4 - Assembly] Cylindrical faces: {cyl_faces_asm} (informational)")
        print(f"[Step 4 - Assembly] {'PASS' if abs(vol4 - expected_vol4) / expected_vol4 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 5: Translate assembly in Z by 0.03125" ---
        final = assembly.translate((0, 0, z_translate))
    
        # --- Debug: Step 5 ---
        bb5 = final.val().BoundingBox()
        vol5 = final.val().Volume()
        plate_zmin_final = -plate_height / 2.0 + z_translate   # = 0.0
        plate_zmax_final =  plate_height / 2.0 + z_translate   # = 0.0625
        cyl_zmin_final   = -cyl_height / 2.0 + z_translate     # = -0.3125
        cyl_zmax_final   =  cyl_height / 2.0 + z_translate     # = 0.375
        print(f"[Step 5 - Translated] BoundingBox: x={bb5.xlen:.5f}, y={bb5.ylen:.5f}, z={bb5.zlen:.5f}")
        print(f"[Step 5 - Translated] Z extent: {bb5.zmin:.5f} to {bb5.zmax:.5f}")
        print(f"[Step 5 - Translated] Expected Z: ~{cyl_zmin_final:.5f} to ~{cyl_zmax_final:.5f}")
        print(f"[Step 5 - Translated] Plate Z after translate: {plate_zmin_final:.5f} to {plate_zmax_final:.5f}")
        print(f"[Step 5 - Translated] Volume: {vol5:.6f} (should match step 4: {vol4:.6f})")
        print(f"[Step 5 - Translated] {'PASS' if abs(vol5 - vol4) < 0.001 else 'MISMATCH: volume changed after translate'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = final.val().BoundingBox()
        solid_shape = final.val()
    
        # Bounding box: X and Y should match plate size (plate wider than cylinder OD=1.0 < 1.3125)
        assert abs(bb_f.xlen - plate_size) < TOL, \
            f"X extent: expected {plate_size}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - plate_size) < TOL, \
            f"Y extent: expected {plate_size}, got {bb_f.ylen}"
    
        # Z extent should match cylinder height (cylinder is taller than plate)
        expected_zlen = cyl_height
        assert abs(bb_f.zlen - expected_zlen) < TOL, \
            f"Z extent: expected {expected_zlen}, got {bb_f.zlen}"
    
        # Z position after translation
        expected_zmin = -cyl_height / 2.0 + z_translate   # -0.3125
        expected_zmax =  cyl_height / 2.0 + z_translate   #  0.375
        assert abs(bb_f.zmin - expected_zmin) < TOL, \
            f"Z min: expected {expected_zmin:.5f}, got {bb_f.zmin:.5f}"
        assert abs(bb_f.zmax - expected_zmax) < TOL, \
            f"Z max: expected {expected_zmax:.5f}, got {bb_f.zmax:.5f}"
    
        # Volume should be preserved after translation
        vol_f = solid_shape.Volume()
        assert abs(vol_f - vol4) < TOL, \
            f"Volume changed after translate: expected {vol4:.6f}, got {vol_f:.6f}"
    
        # Cylindrical faces: 4 from hollow cylinder (split by plate) + 4 from corner holes = 8
        cyl_face_count = final.faces("%Cylinder").size()
        assert cyl_face_count == 8, \
            f"Cylindrical faces: expected 8 (4 hollow cyl + 4 corner holes), got {cyl_face_count}"
    
        # --- Bore hollowness checks ---
        # Plate after translation spans z: 0.0 to 0.0625
        # Cylinder bore is hollow ABOVE plate (z > 0.0625) and BELOW plate (z < 0.0)
        # within the cylinder height range (-0.3125 to 0.375)
    
        # Check bore is hollow above the plate: (0, 0, 0.2) — inside bore (r=0), above plate top
        bore_above = (0.0, 0.0, 0.2)
        assert not solid_shape.isInside(bore_above), \
            f"Bore above plate at {bore_above} should be hollow, but isInside returned True"
    
        # Check bore is hollow below the plate: (0, 0, -0.15) — inside bore, below plate bottom
        bore_below = (0.0, 0.0, -0.15)
        assert not solid_shape.isInside(bore_below), \
            f"Bore below plate at {bore_below} should be hollow, but isInside returned True"
    
        # Check cylinder wall IS solid above plate
        # wall midpoint radius: (0.5 + 0.46875) / 2 = 0.484375"
        wall_mid_r = (cyl_outer_dia / 2.0 + cyl_inner_dia / 2.0) / 2.0  # 0.484375"
        wall_above = (wall_mid_r, 0.0, 0.2)
        assert solid_shape.isInside(wall_above), \
            f"Cylinder wall at {wall_above} should be inside solid, got False"
    
        # Check cylinder wall IS solid below plate
        wall_below = (wall_mid_r, 0.0, -0.15)
        assert solid_shape.isInside(wall_below), \
            f"Cylinder wall at {wall_below} should be inside solid, got False"
    
        # Check plate region OUTSIDE cylinder footprint IS solid
        # Use (0.4, 0.0, 0.03125): x=0.4 > cyl_outer_r=0.5? No, 0.4 < 0.5, inside cylinder footprint
        # Use (0.6, 0.0, 0.03125): x=0.6 > 0.5 (outside cylinder), within plate (< 0.65625)
        # z=0.03125 is within plate z range (0.0 to 0.0625)
        # Also verify (0.6, 0.0) is not near any corner hole:
        # Holes at (±0.55625, ±0.55625), distance from (0.6, 0.0) to nearest hole
        # = sqrt((0.6-0.55625)^2 + (0.0-0.55625)^2) = sqrt(0.00191 + 0.30941) ≈ 0.558" >> hole_radius=0.025
        plate_outside_cyl = (0.6, 0.0, 0.03125)
        assert solid_shape.isInside(plate_outside_cyl), \
            f"Plate region outside cylinder at {plate_outside_cyl} should be inside solid, got False"
    
        # Check a point clearly outside the assembly boundary is NOT inside
        # (0.7, 0.0, 0.03125): x=0.7 > half_plate=0.65625, outside plate
        outside_point = (0.7, 0.0, 0.03125)
        assert not solid_shape.isInside(outside_point), \
            f"Point outside assembly at {outside_point} should not be inside solid, got True"
    
        # Volume sanity bounds
        assert vol_f > 0.05, f"Volume too small: {vol_f:.6f}"
        assert vol_f < 0.25, f"Volume too large: {vol_f:.6f}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"[Final Verification] Assembly: plate {plate_size}x{plate_size}x{plate_height} + hollow cyl OD={cyl_outer_dia} ID={cyl_inner_dia} H={cyl_height}")
        print(f"[Final Verification] Z translated by {z_translate}")
        print(f"[Final Verification] Volume: {vol_f:.6f}")
        print(f"[Final Verification] Cylindrical faces: {cyl_face_count}")
        print(f"[Final Verification] Bounding box: {bb_f.xlen:.5f} x {bb_f.ylen:.5f} x {bb_f.zlen:.5f}")
        print(f"[Final Verification] Z range: {bb_f.zmin:.5f} to {bb_f.zmax:.5f}")
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00983173/gpt_generated.stl')
