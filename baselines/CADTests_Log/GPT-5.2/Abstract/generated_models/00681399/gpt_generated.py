import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------
        # Parameters (mm)
        # -----------------------
        block_side = 40.0
        block_height = 20.0
    
        hole_d = 12.0
        hole_r = hole_d / 2.0
    
        pipe_wall = 2.0
        pipe_outer_d = hole_d + 2.0 * pipe_wall
        pipe_outer_r = pipe_outer_d / 2.0
    
        pipe_height = 18.0  # almost the same as block height
    
        TOL = 1e-2
    
        # -----------------------
        # Step 1: Square block (sketch square, extrude)
        # -----------------------
        result = cq.Workplane("XY").rect(block_side, block_side).extrude(block_height)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = block_side * block_side * block_height
        print(f"[Step 1 - Block] BB (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected=({block_side:.2f},{block_side:.2f},{block_height:.2f})")
        print(f"[Step 1 - Block] Volume={vol1:.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Block] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Block] {'PASS' if (abs(bb1.xlen-block_side)<TOL and abs(bb1.ylen-block_side)<TOL and abs(bb1.zlen-block_height)<TOL) else 'MISMATCH: block dims'}")
    
        # -----------------------
        # Step 2: Center circular hole in top face (negative extrusion / cut)
        # -----------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_hole_vol = math.pi * (hole_r ** 2) * block_height
        expected_vol2 = expected_vol1 - expected_hole_vol
        cyl_faces2 = result.faces("%CYLINDER").size()
        print(f"[Step 2 - Hole] BB (x,y,z)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected=({block_side:.2f},{block_side:.2f},{block_height:.2f})")
        print(f"[Step 2 - Hole] Volume={vol2:.2f} expected~={expected_vol2:.2f} (block - hole)")
        print(f"[Step 2 - Hole] Cylindrical faces={cyl_faces2} expected=1 (single through-hole wall)")
        print(f"[Step 2 - Hole] {'PASS' if (abs(bb2.zlen-block_height)<TOL and cyl_faces2==1) else 'MISMATCH: hole cylinder faces'}")
    
        # -----------------------
        # Step 3: Annulus (pipe) on top face; inner dia == hole dia; outer slightly bigger
        # -----------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(pipe_outer_r)
            .circle(hole_r)          # same as hole -> merges into one continuous inner cylindrical face
            .extrude(pipe_height)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        ring_area = math.pi * (pipe_outer_r**2 - hole_r**2)
        expected_ring_vol = ring_area * pipe_height
        expected_vol3 = expected_vol2 + expected_ring_vol
        cyl_faces3 = result.faces("%CYLINDER").size()
        print(f"[Step 3 - Pipe] BB (x,y,z)=({bb3.xlen:.2f},{bb3.ylen:.2f},{bb3.zlen:.2f}) expected z~={block_height+pipe_height:.2f}")
        print(f"[Step 3 - Pipe] Volume={vol3:.2f} expected~={expected_vol3:.2f} (prev + ring)")
        print(f"[Step 3 - Pipe] Cylindrical faces={cyl_faces3} expected=2 (inner continuous + outer pipe wall)")
        print(f"[Step 3 - Pipe] {'PASS' if (abs(bb3.xlen-block_side)<TOL and abs(bb3.ylen-block_side)<TOL and abs(bb3.zlen-(block_height+pipe_height))<TOL) else 'MISMATCH: overall dims'}")
    
        # -----------------------
        # --- Final object verification ---
        # -----------------------
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - block_side) < TOL, f"X size: expected {block_side}, got {bb.xlen}"
        assert abs(bb.ylen - block_side) < TOL, f"Y size: expected {block_side}, got {bb.ylen}"
        assert abs(bb.zlen - (block_height + pipe_height)) < TOL, f"Z size: expected {block_height + pipe_height}, got {bb.zlen}"
    
        # Centering sanity: model centered in X/Y about origin
        assert abs((bb.xmin + bb.xmax) * 0.5) < TOL, f"Center X: expected ~0, got {(bb.xmin + bb.xmax) * 0.5}"
        assert abs((bb.ymin + bb.ymax) * 0.5) < TOL, f"Center Y: expected ~0, got {(bb.ymin + bb.ymax) * 0.5}"
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: inner (hole + pipe bore) and outer (pipe OD)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner + outer), got {cyl_faces}"
    
        # Volume check (allow small kernel tolerance)
        expected_vol = expected_vol3
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f} (rel err {rel_err:.3f})"
    
        # Hole existence: point on axis in block should be void (not inside solid)
        test_pt_void = (0, 0, block_height * 0.5)
        assert not final.isInside(test_pt_void, tolerance=1e-6), (
            f"Hole check: expected point {test_pt_void} to be in void (not inside solid)"
        )
    
        # Pipe wall existence: point in annulus region above block should be solid
        mid_r = (hole_r + pipe_outer_r) * 0.5
        test_pt_solid = (mid_r, 0, block_height + pipe_height * 0.5)
        assert final.isInside(test_pt_solid, tolerance=1e-6), (
            f"Pipe wall check: expected point {test_pt_solid} to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681399/gpt_generated.stl')
