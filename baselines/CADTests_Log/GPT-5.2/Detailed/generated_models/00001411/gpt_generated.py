import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        h = 1.5
        r = 0.014425
        d = 2 * r
        expected_vol = math.pi * (r ** 2) * h
    
        # --- Step 1: Create cylinder (height=1.5, radius=0.014425) ---
        # CadQuery cylinder is centered on the workplane origin by default (about Z),
        # so Z extent should be h, and XY extents should be diameter.
        result = cq.Workplane("XY").cylinder(height=h, radius=r)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
    
        print("[Step 1 - Cylinder] BoundingBox (lens): "
              f"x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Cylinder] Expected (lens): x={d:.6f}, y={d:.6f}, z={h:.6f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.10f}")
        print(f"[Step 1 - Cylinder] Expected volume: {expected_vol:.10f}")
        print(f"[Step 1 - Cylinder] Faces: total={face_count} (expected: 3)")
        print(f"[Step 1 - Cylinder] Face types: %Cylinder={cyl_faces} (expected: 1), %Plane={plane_faces} (expected: 2)")
    
        dim_ok = (abs(bb.xlen - d) < 1e-6 and abs(bb.ylen - d) < 1e-6 and abs(bb.zlen - h) < 1e-6)
        faces_ok = (face_count == 3 and cyl_faces == 1 and plane_faces == 2)
        vol_ok = (abs(vol - expected_vol) / expected_vol) < 1e-6 if expected_vol != 0 else False
    
        print(f"[Step 1 - Cylinder] {'PASS' if (dim_ok and faces_ok and vol_ok) else 'MISMATCH: check dimensions/faces/volume'}")
    
        # --- Final object verification ---
        TOL_DIM = 1e-6
        TOL_VOL_REL = 1e-6
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - d) < TOL_DIM, f"X length: expected {d}, got {bb.xlen}"
        assert abs(bb.ylen - d) < TOL_DIM, f"Y length: expected {d}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL_DIM, f"Z length: expected {h}, got {bb.zlen}"
    
        # Face counts/types (deterministic for a simple cylinder)
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Volume
        vol = result.val().Volume()
        expected_vol = math.pi * (r ** 2) * h
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else float("inf")
        assert rel_err < TOL_VOL_REL, f"Volume: expected {expected_vol}, got {vol} (rel_err={rel_err})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00001411/gpt_generated.stl')
