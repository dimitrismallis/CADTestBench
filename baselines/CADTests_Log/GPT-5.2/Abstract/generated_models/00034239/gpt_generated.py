import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        plate_w = 60.0     # X size
        plate_h = 60.0     # Y size (square)
        plate_t = 6.0      # thickness (Z)
    
        big_hole_d = 30.0
        small_hole_d = 8.0
        small_hole_offset_x = 20.0  # left/right from center
    
        TOL = 1e-2
    
        # --- Step 1: Base rectangle plate extruded ---
        result = cq.Workplane("XY").rect(plate_w, plate_h).extrude(plate_t)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_w * plate_h * plate_t
        print(f"[Step 1 - Base plate] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({plate_w:.2f},{plate_h:.2f},{plate_t:.2f})")
        print(f"[Step 1 - Base plate] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} (expected 6 for a box-like extrusion)")
        print(f"[Step 1 - Base plate] Planar faces={result.faces('%Plane').size()} (expected 6)")
        print("[Step 1 - Base plate] " +
              ("PASS" if (abs(bb.xlen - plate_w) < TOL and abs(bb.ylen - plate_h) < TOL and abs(bb.zlen - plate_t) < TOL) else "MISMATCH: plate dimensions"))
    
        # --- Step 2: Cut big center circular hole (through all) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(big_hole_d)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        big_r = big_hole_d / 2.0
        expected_vol = plate_w * plate_h * plate_t - (math.pi * big_r**2 * plate_t)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Big center hole] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected unchanged=({plate_w:.2f},{plate_h:.2f},{plate_t:.2f})")
        print(f"[Step 2 - Big center hole] Volume={vol:.2f} expected~={expected_vol:.2f}")
        print(f"[Step 2 - Big center hole] Cylindrical faces={cyl_faces} (expected 1 hole -> 1 cylindrical face)")
        print("[Step 2 - Big center hole] " +
              ("PASS" if (abs(bb.xlen - plate_w) < TOL and abs(bb.ylen - plate_h) < TOL and abs(bb.zlen - plate_t) < TOL and cyl_faces >= 1) else "MISMATCH: hole/bounds"))
    
        # --- Step 3: Cut two small holes left and right of big hole ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-small_hole_offset_x, 0.0), (small_hole_offset_x, 0.0)])
            .hole(small_hole_d)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        small_r = small_hole_d / 2.0
        expected_vol = (
            plate_w * plate_h * plate_t
            - (math.pi * big_r**2 * plate_t)
            - 2.0 * (math.pi * small_r**2 * plate_t)
        )
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Two small holes] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected unchanged=({plate_w:.2f},{plate_h:.2f},{plate_t:.2f})")
        print(f"[Step 3 - Two small holes] Volume={vol:.2f} expected~={expected_vol:.2f}")
        print(f"[Step 3 - Two small holes] Cylindrical faces={cyl_faces} (expected 3 holes -> 3 cylindrical faces)")
        print("[Step 3 - Two small holes] " +
              ("PASS" if (abs(bb.xlen - plate_w) < TOL and abs(bb.ylen - plate_h) < TOL and abs(bb.zlen - plate_t) < TOL and cyl_faces >= 3) else "MISMATCH: small holes/bounds"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - plate_w) < TOL, f"Overall X size: expected {plate_w}, got {bb.xlen}"
        assert abs(bb.ylen - plate_h) < TOL, f"Overall Y size: expected {plate_h}, got {bb.ylen}"
        assert abs(bb.zlen - plate_t) < TOL, f"Overall Z size: expected {plate_t}, got {bb.zlen}"
    
        # Hole faces: each through-hole contributes one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (3 through-holes), got {cyl_faces}"
    
        # Volume check (within 2% relative tolerance)
        expected_vol = (
            plate_w * plate_h * plate_t
            - (math.pi * (big_hole_d / 2.0) ** 2 * plate_t)
            - 2.0 * (math.pi * (small_hole_d / 2.0) ** 2 * plate_t)
        )
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Sanity: top and bottom faces should still exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00034239/gpt_generated.stl')
