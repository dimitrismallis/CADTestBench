import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        Lx = 90.0
        Ly = 60.0
        Hz = 30.0
    
        cut_Lx = (2.0 / 3.0) * Lx  # 60
        cut_Ly = 40.0
        cut_depth = 25.0  # leaves 5mm at bottom
    
        cut_center_y = (Ly / 2.0) - (cut_Ly / 2.0)  # connect to +Y top edge
        cut_center_x = 0.0
    
        # --- Step 1: Base block (rect sketch + extrude) ---
        result = cq.Workplane("XY").rect(Lx, Ly).extrude(Hz)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = Lx * Ly * Hz
        print("[Step 1 - Base block] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {Lx:.2f}, {Ly:.2f}, {Hz:.2f})")
        print(f"[Step 1 - Base block] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base block] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-Lx)<1e-6 and abs(bb1.ylen-Ly)<1e-6 and abs(bb1.zlen-Hz)<1e-6) else 'MISMATCH'}")
    
        # --- Step 2: Cutout from top face (rect sketch + cutBlind negative) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_center_x, cut_center_y)
            .rect(cut_Lx, cut_Ly)
            .cutBlind(-cut_depth)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_cut_vol = cut_Lx * cut_Ly * cut_depth
        expected_vol2 = expected_vol1 - expected_cut_vol
        print("[Step 2 - Cutout] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected unchanged {Lx:.2f}, {Ly:.2f}, {Hz:.2f})")
        print(f"[Step 2 - Cutout] Volume: {vol2:.2f} (expected {expected_vol2:.2f} = base - cutout)")
        print(f"[Step 2 - Cutout] Total faces: {result.faces().size()} (should be > 6 after cut)")
        print(f"[Step 2 - Cutout] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.xlen-Lx)<1e-6 and abs(bb2.ylen-Ly)<1e-6 and abs(bb2.zlen-Hz)<1e-6) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall size unchanged
        assert abs(bb.xlen - Lx) < TOL, f"Overall X expected {Lx}, got {bb.xlen}"
        assert abs(bb.ylen - Ly) < TOL, f"Overall Y expected {Ly}, got {bb.ylen}"
        assert abs(bb.zlen - Hz) < TOL, f"Overall Z expected {Hz}, got {bb.zlen}"
    
        # Volume check
        expected_final_vol = expected_vol1 - expected_cut_vol
        assert abs(vol - expected_final_vol) / expected_final_vol < 0.02, (
            f"Volume expected ~{expected_final_vol}, got {vol}"
        )
    
        # Topology sanity
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert result.faces().size() == 10, f"Expected 10 faces after rectangular pocket cut, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 10, f"Expected all planar faces, got {result.faces('%Plane').size()} planar"
    
        # Feature verification using line intersection (robust against point-in-solid classification issues):
        # 1) Line through cut region near the opening should intersect more than 2 faces
        #    (top outer face boundary + internal pocket bottom face + bottom face, etc.)
        p_cut = (0.0, Ly/2.0 - 2.0, 0.0)  # inside cut window close to top edge
        faces_cut_line = solid.facesIntersectedByLine(p_cut, (0, 0, 1), tol=1e-4)
        print(f"[Final check] Faces intersected by vertical line in cut region: {len(faces_cut_line)} (expected > 2)")
    
        # 2) Line through uncut region (negative Y) should intersect exactly 2 faces (top and bottom)
        p_solid = (0.0, -Ly/2.0 + 5.0, 0.0)
        faces_solid_line = solid.facesIntersectedByLine(p_solid, (0, 0, 1), tol=1e-4)
        print(f"[Final check] Faces intersected by vertical line in solid region: {len(faces_solid_line)} (expected 2)")
    
        assert len(faces_cut_line) > 2, (
            f"Expected >2 intersected faces through cut region, got {len(faces_cut_line)}"
        )
        assert len(faces_solid_line) == 2, (
            f"Expected 2 intersected faces through uncut region, got {len(faces_solid_line)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00682073/gpt_generated.stl')
