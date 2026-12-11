import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 120.0   # length (X)
        W = 30.0    # width  (Y)
        T = 6.0     # thickness (Z) - "small amount"
    
        hole_d = 4.0
        hole_r = hole_d / 2.0
    
        # Triangular hole pattern (on top face), centered in part
        tri_dx = 12.0  # horizontal spacing between the two bottom holes
        tri_dy = 10.0  # vertical spacing from bottom row to top hole
    
        hole_pts = [
            (-tri_dx / 2.0, -tri_dy / 2.0),  # bottom-left
            ( tri_dx / 2.0, -tri_dy / 2.0),  # bottom-right
            ( 0.0,           tri_dy / 2.0),  # top-center
        ]
    
        # --- Step 1: Base long rectangle extruded ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol_1 = L * W * T
        print(f"[Step 1 - Base] BoundingBox (mm): x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base] Volume (mm^3): {s1.Volume():.2f} (expected {expected_vol_1:.2f})")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] PASS/MISMATCH: {'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-T)<1e-6) else 'MISMATCH'}")
    
        # --- Step 2: Three holes in triangular formation (through) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        hole_vol = 3.0 * math.pi * (hole_r ** 2) * T
        expected_vol_2 = expected_vol_1 - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Holes] BoundingBox (mm): x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected unchanged {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Holes] Volume (mm^3): {s2.Volume():.2f} (expected {expected_vol_2:.2f})")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected 3)")
        print(f"[Step 2 - Holes] Total faces: {result.faces().size()} (expected >= 6)")
        print(f"[Step 2 - Holes] PASS/MISMATCH: {'PASS' if (abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-T)<1e-6 and cyl_faces==3) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size unchanged by holes
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Three holes -> three cylindrical faces (one per through-hole)
        assert result.faces("%Cylinder").size() == 3, f"Cylindrical faces: expected 3, got {result.faces('%Cylinder').size()}"
    
        # Volume check (within a small tolerance)
        expected_vol = expected_vol_1 - hole_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Sanity: ensure there is material at center, and a hole at one hole center
        assert solid.isInside((0, 0, T/2.0), tolerance=1e-6), "Expected point at (0,0,T/2) to be inside solid"
        assert not solid.isInside((hole_pts[2][0], hole_pts[2][1], T/2.0), tolerance=1e-6), "Expected point at top-hole center to be inside the hole (not inside solid)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00996473/gpt_generated.stl')
