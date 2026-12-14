import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        plate_size = 40.0
        plate_thk = 3.0
    
        hole_d = 2.0
        corner_margin = 4.0
    
        tube_od = 18.0
        tube_id = 12.0
        tube_h = 12.0
    
        TOL = 1e-2
    
        # --- Step 1: Square plate (slightly extruded) ---
        result = cq.Workplane("XY").box(plate_size, plate_size, plate_thk, centered=(True, True, True))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = plate_size * plate_size * plate_thk
        print("[Step 1 - Plate] BoundingBox (x,y,z): "
              f"{bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f} (expected {plate_size:.2f}, {plate_size:.2f}, {plate_thk:.2f})")
        print(f"[Step 1 - Plate] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Plate] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Plate] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb.xlen-plate_size)<TOL and abs(bb.ylen-plate_size)<TOL and abs(bb.zlen-plate_thk)<TOL) else 'MISMATCH'}")
    
        # --- Step 2: Four tiny circular through-holes near corners ---
        hole_rect = plate_size - 2 * corner_margin
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(hole_rect, hole_rect, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_r = hole_d / 2.0
        expected_hole_vol = 4 * (math.pi * hole_r * hole_r * plate_thk)
        expected_vol2 = expected_vol1 - expected_hole_vol
        cyl_faces2 = result.faces("%Cylinder").size()
        print("[Step 2 - Corner holes] BoundingBox (x,y,z): "
              f"{bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f} (expected unchanged {plate_size:.2f}, {plate_size:.2f}, {plate_thk:.2f})")
        print(f"[Step 2 - Corner holes] Volume: {vol2:.2f} (expected ~{expected_vol2:.2f})")
        print(f"[Step 2 - Corner holes] Cylindrical faces: {cyl_faces2} (expected at least 4)")
        print(f"[Step 2 - Corner holes] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb.zlen-plate_thk)<TOL and cyl_faces2>=4) else 'MISMATCH'}")
    
        # --- Step 3: Hollow cylinder (tube), centered in XY and Z, tall enough to pass through plate ---
        tube = (
            cq.Workplane("XY")
            .circle(tube_od / 2.0)
            .circle(tube_id / 2.0)
            .extrude(tube_h)
            .translate((0, 0, -tube_h / 2.0))
        )
    
        # --- Debug: Step 3 ---
        bb_t = tube.val().BoundingBox()
        vol_t = tube.val().Volume()
        expected_tube_vol = math.pi * ((tube_od / 2.0) ** 2 - (tube_id / 2.0) ** 2) * tube_h
        print("[Step 3 - Tube] BoundingBox (x,y,z): "
              f"{bb_t.xlen:.2f}, {bb_t.ylen:.2f}, {bb_t.zlen:.2f} (expected {tube_od:.2f}, {tube_od:.2f}, {tube_h:.2f})")
        print(f"[Step 3 - Tube] zmin,zmax: {bb_t.zmin:.2f}, {bb_t.zmax:.2f} (expected {-tube_h/2.0:.2f}, {tube_h/2.0:.2f})")
        print(f"[Step 3 - Tube] Volume: {vol_t:.2f} (expected ~{expected_tube_vol:.2f})")
        print(f"[Step 3 - Tube] Cylindrical faces: {tube.faces('%Cylinder').size()} (expected 2)")
        print(f"[Step 3 - Tube] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb_t.zlen-tube_h)<TOL and abs(bb_t.zmin + tube_h/2.0)<TOL and tube.faces('%Cylinder').size()==2) else 'MISMATCH'}")
    
        # --- Step 4: Union tube with plate (intersecting at center; tube extends through plate) ---
        result = result.union(tube)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_z = tube_h  # tube dominates overall Z because it is taller than plate
        tube_area = math.pi * ((tube_od / 2.0) ** 2 - (tube_id / 2.0) ** 2)
        overlap_vol = tube_area * plate_thk
        expected_vol4 = expected_vol2 + expected_tube_vol - overlap_vol
        cyl_faces4 = result.faces("%Cylinder").size()
        print("[Step 4 - Union] BoundingBox (x,y,z): "
              f"{bb4.xlen:.2f}, {bb4.ylen:.2f}, {bb4.zlen:.2f} (expected x~{plate_size:.2f}, y~{plate_size:.2f}, z~{expected_z:.2f})")
        print(f"[Step 4 - Union] Volume: {vol4:.2f} (expected ~{expected_vol4:.2f})")
        print(f"[Step 4 - Union] Cylindrical faces: {cyl_faces4} (expected >= 6; may be higher due to face-splitting at intersections)")
        print(f"[Step 4 - Union] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 4 - Union] PASS/MISMATCH: "
              f"{'PASS' if (result.solids().size()==1 and abs(bb4.zlen-expected_z)<TOL and cyl_faces4>=6) else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: plate defines X/Y, tube defines Z
        assert abs(bb.xlen - plate_size) < TOL, f"X size: expected {plate_size}, got {bb.xlen}"
        assert abs(bb.ylen - plate_size) < TOL, f"Y size: expected {plate_size}, got {bb.ylen}"
        assert abs(bb.zlen - tube_h) < TOL, f"Z size: expected {tube_h} (tube extends through plate), got {bb.zlen}"
    
        # Single combined solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: at least 6 (4 holes + tube inner + tube outer).
        # Intersection operations commonly split cylinders into multiple faces -> allow >= 6.
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final >= 6, f"Cylindrical faces: expected >=6, got {cyl_faces_final}"
    
        # Volume check (allow small tolerance)
        vol_final = solid.Volume()
        rel_err = abs(vol_final - expected_vol4) / expected_vol4
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol4:.2f}, got {vol_final:.2f}, rel_err={rel_err:.3f}"
    
        # Centered in XY and Z by construction
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox expected near (0,0,0), got ({cbb.x:.3f}, {cbb.y:.3f}, {cbb.z:.3f})"
        )
    
        # Tube truly extends through the plate: union should extend beyond plate in both directions
        assert bb.zmax > plate_thk / 2.0 + 1.0, f"Expected tube to extend above plate; zmax={bb.zmax:.2f}"
        assert bb.zmin < -plate_thk / 2.0 - 1.0, f"Expected tube to extend below plate; zmin={bb.zmin:.2f}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00983173/gpt_generated.stl')
