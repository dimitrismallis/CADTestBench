import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 80.0   # length (shared elongated edge direction)
        W = 40.0   # width of each rectangle
        T = 2.0    # marginal extrusion thickness
        TOL = 1e-3
    
        # --- Step 1: Floor plate (thin in Z) ---
        floor = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = floor.val().BoundingBox()
        vol1 = floor.val().Volume()
        expected_vol1 = L * W * T
        print(f"[Step 1 - Floor plate] BB (x,y,z)=({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) expected=({L:.3f},{W:.3f},{T:.3f})")
        print(f"[Step 1 - Floor plate] Volume={vol1:.3f} expected={expected_vol1:.3f}")
        print(f"[Step 1 - Floor plate] Faces={floor.faces().size()} expected=6")
        print(f"[Step 1 - Floor plate] PASS={abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL and abs(vol1-expected_vol1)<1e-6}")
    
        # --- Step 2: Wall plate (thin in Y), perpendicular to floor, same L/W/T ---
        wall = cq.Workplane("XY").box(L, T, W, centered=True).translate((0, W/2, T/2))
    
        # --- Debug: Step 2 ---
        bb2 = wall.val().BoundingBox()
        vol2 = wall.val().Volume()
        expected_vol2 = L * W * T
        print(f"[Step 2 - Wall plate] BB (x,y,z)=({bb2.xlen:.3f},{bb2.ylen:.3f},{bb2.zlen:.3f}) expected=({L:.3f},{T:.3f},{W:.3f})")
        print(f"[Step 2 - Wall plate] BB mins (y,z)=({bb2.ymin:.3f},{bb2.zmin:.3f}) expected approx=({(W/2 - T/2):.3f},{(T/2 - W/2):.3f})")
        print(f"[Step 2 - Wall plate] Volume={vol2:.3f} expected={expected_vol2:.3f}")
        print(f"[Step 2 - Wall plate] Faces={wall.faces().size()} expected=6")
        ok_step2 = (
            abs(bb2.xlen - L) < TOL and
            abs(bb2.ylen - T) < TOL and
            abs(bb2.zlen - W) < TOL and
            abs(vol2 - expected_vol2) < 1e-6
        )
        print(f"[Step 2 - Wall plate] PASS={ok_step2}")
    
        # --- Step 3: Union into final L-shape ---
        result = floor.union(wall)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
    
        # Intersection region:
        # X overlap = L
        # Y overlap = T/2 (wall straddles y=W/2, floor ends at y=W/2)
        # Z overlap = T (floor thickness is fully within wall's Z span)
        overlap_vol = L * (T / 2.0) * T  # L*T^2/2
        expected_vol3 = expected_vol1 + expected_vol2 - overlap_vol
    
        print(f"[Step 3 - Union] BB (x,y,z)=({bb3.xlen:.3f},{bb3.ylen:.3f},{bb3.zlen:.3f}) expected=({L:.3f},{(W + T/2):.3f},{W:.3f})")
        print(f"[Step 3 - Union] Volume={vol3:.3f} expected={expected_vol3:.3f} (2 plates minus overlap {overlap_vol:.3f})")
        print(f"[Step 3 - Union] Solids={result.solids().size()} expected=1")
        print(f"[Step 3 - Union] Faces total={result.faces().size()} (info)")
        print(f"[Step 3 - Union] PASS={abs(bb3.xlen-L)<TOL and abs(bb3.ylen-(W+T/2))<TOL and abs(bb3.zlen-W)<TOL and abs(vol3-expected_vol3)<1e-6}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x, exp_y, exp_z = L, (W + T/2), W
        assert abs(bb.xlen - exp_x) < 1e-2, f"X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < 1e-2, f"Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < 1e-2, f"Z length: expected {exp_z}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        expected_final_vol = expected_vol3
        rel_err = abs(solid.Volume() - expected_final_vol) / expected_final_vol
        assert rel_err < 1e-6, f"Volume: expected {expected_final_vol}, got {solid.Volume()} (rel err {rel_err:.6f})"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == result.faces().size(), f"Expected all faces planar; plane={plane_faces}, total={result.faces().size()}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00002221/gpt_generated.stl')
