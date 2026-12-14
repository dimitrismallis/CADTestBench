import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        plate_L = 80.0
        plate_W = 50.0
        plate_T = 8.0
    
        tube_h = 20.0
        tube_od = 24.0
        tube_id = 16.0
    
        TOL = 1e-2
    
        # --- Step 1: Create rectangle and extrude into base plate ---
        result = cq.Workplane("XY").rect(plate_L, plate_W).extrude(plate_T)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = plate_L * plate_W * plate_T
        print(f"[Step 1 - Base plate] BoundingBox (LxWxT): {bb1.xlen:.2f} x {bb1.ylen:.2f} x {bb1.zlen:.2f} (expected {plate_L:.2f} x {plate_W:.2f} x {plate_T:.2f})")
        print(f"[Step 1 - Base plate] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base plate] {'PASS' if (abs(bb1.xlen-plate_L)<TOL and abs(bb1.ylen-plate_W)<TOL and abs(bb1.zlen-plate_T)<TOL) else 'MISMATCH: plate dimensions'}")
    
        # --- Step 2: Create hollow cylinder (tube) centered on plate and extrude upward ---
        # Build tube from top face so it sits on the plate, centered at origin.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(tube_od / 2.0)
            .circle(tube_id / 2.0)
            .extrude(tube_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        tube_area = math.pi * ((tube_od / 2.0) ** 2 - (tube_id / 2.0) ** 2)
        expected_vol2 = expected_vol1 + tube_area * tube_h
        cyl_faces = result.faces("%Cylinder").size()
        top_z_expected = plate_T + tube_h
        print(f"[Step 2 - Tube] BoundingBox: {bb2.xlen:.2f} x {bb2.ylen:.2f} x {bb2.zlen:.2f} (expected Z height {top_z_expected:.2f})")
        print(f"[Step 2 - Tube] Volume: {vol2:.2f} (expected ~{expected_vol2:.2f})")
        print(f"[Step 2 - Tube] Cylindrical faces: {cyl_faces} (expected: >= 2 for inner/outer tube walls)")
        print(f"[Step 2 - Tube] Faces total: {result.faces().size()}")
        print(f"[Step 2 - Tube] {'PASS' if abs(bb2.zlen-top_z_expected)<TOL else 'MISMATCH: overall height'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        expected_height = plate_T + tube_h
    
        # Bounding box checks
        assert abs(bb.xlen - plate_L) < TOL, f"Overall X length: expected {plate_L}, got {bb.xlen}"
        assert abs(bb.ylen - plate_W) < TOL, f"Overall Y width: expected {plate_W}, got {bb.ylen}"
        assert abs(bb.zlen - expected_height) < TOL, f"Overall Z height: expected {expected_height}, got {bb.zlen}"
    
        # Z min/max (plate extruded from XY => should start at z=0)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_height) < TOL, f"Z max: expected {expected_height}, got {bb.zmax}"
    
        # Volume check (plate + tube)
        expected_vol = expected_vol1 + tube_area * tube_h
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f} (rel err {rel_err:.3f})"
    
        # Feature checks: there should be cylindrical faces (tube OD + tube ID; plus potentially none from plate)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, f"Cylindrical faces: expected at least 2 (tube inner/outer), got {cyl_count}"
    
        # Sanity: should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1 solid, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521895/gpt_generated.stl')
