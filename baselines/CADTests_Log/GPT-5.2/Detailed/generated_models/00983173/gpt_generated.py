import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        INCH = 25.4
        TOL = 1e-2  # mm
    
        # --- Parameters (inches) ---
        plate_side_in = 1.3125
        plate_thk_in = 0.0625
    
        hole_d_in = 0.05
        hole_edge_offset_in = 0.10  # "near corner" offset from each adjacent edge
    
        tube_od_in = 1.0
        tube_id_in = 0.9375
        tube_h_in = 0.6875
    
        z_shift_in = 0.03125
    
        # --- Convert to mm ---
        plate_side = plate_side_in * INCH
        plate_thk = plate_thk_in * INCH
    
        hole_d = hole_d_in * INCH
        hole_r = hole_d / 2.0
        hole_edge_offset = hole_edge_offset_in * INCH
        hole_rect_side = plate_side - 2.0 * hole_edge_offset
    
        tube_od = tube_od_in * INCH
        tube_id = tube_id_in * INCH
        tube_or = tube_od / 2.0
        tube_ir = tube_id / 2.0
        tube_h = tube_h_in * INCH
    
        z_shift = z_shift_in * INCH
    
        # Hole center coordinates (relative to origin, in XY)
        hx = hole_rect_side / 2.0
        hy = hole_rect_side / 2.0
        hole_centers_xy = [(hx, hy), (-hx, hy), (hx, -hy), (-hx, -hy)]
    
        # --------------------------
        # --- Step 1: Plate block ---
        # --------------------------
        plate = cq.Workplane("XY").box(plate_side, plate_side, plate_thk, centered=True)
    
        # --- Debug: Step 1 ---
        bb = plate.val().BoundingBox()
        vol = plate.val().Volume()
        expected_vol_plate = plate_side * plate_side * plate_thk
        print(f"[Step 1 - Plate] BoundingBox (mm): x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Plate] Expected (mm): x=y={plate_side:.4f}, z={plate_thk:.4f}")
        print(f"[Step 1 - Plate] Volume (mm^3): {vol:.2f}, expected {expected_vol_plate:.2f}")
        print(f"[Step 1 - Plate] Faces: {plate.faces().size()} (expected 6)")
        print(f"[Step 1 - Plate] {'PASS' if (abs(bb.xlen-plate_side)<TOL and abs(bb.ylen-plate_side)<TOL and abs(bb.zlen-plate_thk)<TOL) else 'MISMATCH: plate dims'}")
    
        # --------------------------------------------
        # --- Step 2: Four corner through-holes -------
        # --------------------------------------------
        plate_holes = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(hole_rect_side, hole_rect_side, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb = plate_holes.val().BoundingBox()
        vol = plate_holes.val().Volume()
        hole_vol = 4.0 * math.pi * (hole_r**2) * plate_thk
        expected_vol2 = expected_vol_plate - hole_vol
        cyl_faces = plate_holes.faces("%Cylinder").size()
        print(f"[Step 2 - Holes] BoundingBox (mm): x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f} (should match plate)")
        print(f"[Step 2 - Holes] Volume (mm^3): {vol:.2f}, expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected 4)")
        print(f"[Step 2 - Holes] {'PASS' if (abs(bb.xlen-plate_side)<TOL and abs(bb.ylen-plate_side)<TOL and abs(bb.zlen-plate_thk)<TOL and cyl_faces==4) else 'MISMATCH: holes'}")
    
        # --------------------------------------------
        # --- Step 3: Hollow cylinder (tube) ----------
        # --------------------------------------------
        tube = (
            cq.Workplane("XY")
            .circle(tube_or)
            .circle(tube_ir)
            .extrude(tube_h, combine=False)
            .translate((0, 0, -tube_h / 2.0))  # center about Z=0
        )
    
        # --- Debug: Step 3 ---
        bb = tube.val().BoundingBox()
        vol = tube.val().Volume()
        expected_tube_vol = math.pi * (tube_or**2 - tube_ir**2) * tube_h
        cyl_faces = tube.faces("%Cylinder").size()
        print(f"[Step 3 - Tube] BoundingBox (mm): x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}, zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
        print(f"[Step 3 - Tube] Expected (mm): x=y={tube_od:.4f}, z={tube_h:.4f}, zmin={-tube_h/2:.4f}, zmax={tube_h/2:.4f}")
        print(f"[Step 3 - Tube] Volume (mm^3): {vol:.2f}, expected ~{expected_tube_vol:.2f}")
        print(f"[Step 3 - Tube] Cylindrical faces: {cyl_faces} (expected 2)")
        print(f"[Step 3 - Tube] {'PASS' if (abs(bb.xlen-tube_od)<TOL and abs(bb.ylen-tube_od)<TOL and abs(bb.zlen-tube_h)<TOL and abs(bb.zmin + tube_h/2)<TOL) else 'MISMATCH: tube placement'}")
    
        # ---------------------------------------------------
        # --- Step 4: Union tube with plate-with-holes -------
        # ---------------------------------------------------
        assembly = plate_holes.union(tube)
    
        # --- Debug: Step 4 ---
        bb = assembly.val().BoundingBox()
        vol = assembly.val().Volume()
        exp_x = plate_side
        exp_z = tube_h
        print(f"[Step 4 - Union] BoundingBox (mm): x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}, zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
        print(f"[Step 4 - Union] Expected bbox lens approx (mm): x=y={exp_x:.4f}, z={exp_z:.4f}")
        print(f"[Step 4 - Union] Volume (mm^3): {vol:.2f}")
        print(f"[Step 4 - Union] Faces: {assembly.faces().size()}, Cyl faces: {assembly.faces('%Cylinder').size()}")
        print(f"[Step 4 - Union] {'PASS' if (abs(bb.xlen-exp_x)<TOL and abs(bb.ylen-exp_x)<TOL and abs(bb.zlen-exp_z)<TOL) else 'MISMATCH: union bbox'}")
    
        # ---------------------------------------
        # --- Step 5: Translate in +Z slightly ---
        # ---------------------------------------
        result = assembly.translate((0, 0, z_shift))
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        ctr = result.val().Center()
        exp_zmin = -tube_h / 2.0 + z_shift
        exp_zmax = tube_h / 2.0 + z_shift
        print(f"[Step 5 - Translate] BoundingBox (mm): zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}, zlen={bb.zlen:.4f}")
        print(f"[Step 5 - Translate] Expected zmin~{exp_zmin:.4f}, zmax~{exp_zmax:.4f}, zlen~{tube_h:.4f}")
        print(f"[Step 5 - Translate] Center (mm): x={ctr.x:.4f}, y={ctr.y:.4f}, z={ctr.z:.4f} (expected ~{z_shift:.4f})")
        print(f"[Step 5 - Translate] {'PASS' if (abs(bb.zmin-exp_zmin)<TOL and abs(bb.zmax-exp_zmax)<TOL and abs(ctr.z - z_shift)<TOL) else 'MISMATCH: translation'}")
    
        # -------------------------------
        # --- Final object verification ---
        # -------------------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - plate_side) < TOL, f"Overall X length: expected {plate_side:.4f} mm, got {bb.xlen:.4f} mm"
        assert abs(bb.ylen - plate_side) < TOL, f"Overall Y length: expected {plate_side:.4f} mm, got {bb.ylen:.4f} mm"
        assert abs(bb.zlen - tube_h) < TOL, f"Overall Z length: expected {tube_h:.4f} mm, got {bb.zlen:.4f} mm"
    
        exp_zmin = -tube_h/2 + z_shift
        exp_zmax = tube_h/2 + z_shift
        assert abs(bb.zmin - exp_zmin) < TOL, f"zmin: expected {exp_zmin:.4f} mm, got {bb.zmin:.4f} mm"
        assert abs(bb.zmax - exp_zmax) < TOL, f"zmax: expected {exp_zmax:.4f} mm, got {bb.zmax:.4f} mm"
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 6, f"Cylindrical faces: expected at least 6 (tube+holes), got {cyl_faces}"
    
        # Verify each corner hole by point-in-solid tests:
        # At each hole center, a point at plate mid-Z should be OUTSIDE solid (in the void).
        # A point slightly offset from center (but still well inside the plate) should be INSIDE solid.
        z_mid_plate = z_shift  # plate centered at 0 before translate, so mid-plane after translate is z_shift
        radial_outside = hole_r * 0.5  # inside the hole
        radial_inside = hole_r * 2.0   # outside the hole (in material), still near corner
    
        for (x, y) in hole_centers_xy:
            p_void = (x + radial_outside, y, z_mid_plate)
            p_mat = (x + radial_inside, y, z_mid_plate)
    
            is_void_inside = solid.isInside(p_void, tolerance=1e-6)
            is_mat_inside = solid.isInside(p_mat, tolerance=1e-6)
    
            assert is_void_inside is False, (
                f"Hole void check failed at center near ({x:.3f},{y:.3f}) mm: "
                f"point {p_void} should be outside solid (in hole), but isInside returned {is_void_inside}"
            )
            assert is_mat_inside is True, (
                f"Hole material check failed near ({x:.3f},{y:.3f}) mm: "
                f"point {p_mat} should be inside solid (in plate material), but isInside returned {is_mat_inside}"
            )
    
        # Volume check (approximate):
        expected_vol_plate = plate_side * plate_side * plate_thk
        hole_vol = 4.0 * math.pi * (hole_r**2) * plate_thk
        plate_vol_net = expected_vol_plate - hole_vol
        tube_vol = math.pi * (tube_or**2 - tube_ir**2) * tube_h
        overlap_vol = math.pi * (tube_or**2 - tube_ir**2) * plate_thk
        expected_final_vol = plate_vol_net + tube_vol - overlap_vol
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_final_vol:.2f} mm^3, got {actual_vol:.2f} mm^3 "
            f"(rel err {rel_err*100:.2f}%)"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00983173/gpt_generated.stl')
