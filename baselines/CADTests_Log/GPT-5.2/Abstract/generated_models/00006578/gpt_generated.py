import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 80.0   # plate length (X)
        W = 50.0   # plate width  (Y)
        T = 6.0    # plate thickness (Z)
    
        hole_d = 4.0
        edge_margin = 8.0  # how close to corners (distance from each edge to hole center)
    
        TOL = 1e-2
    
        # --- Step 1: Create base rectangular plate ---
        result = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * T
        print(f"[Step 1 - Plate] BoundingBox (x,y,z): {bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} | expected: {L:.2f}, {W:.2f}, {T:.2f}")
        print(f"[Step 1 - Plate] Volume: {s1.Volume():.2f} | expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Plate] Faces: {result.faces().size()} | expected: 6")
        print(f"[Step 1 - Plate] PASS={abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL and abs(s1.Volume()-expected_vol1)<1e-6}")
    
        # --- Step 2: Add four corner holes (through) ---
        # Use a construction rectangle inset by edge_margin, then drill at its vertices.
        rect_x = L - 2 * edge_margin
        rect_y = W - 2 * edge_margin
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(rect_x, rect_y, forConstruction=True)
            .vertices()
            .hole(hole_d)  # through-hole through the whole part by default
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        hole_r = hole_d / 2.0
        hole_vol = 4.0 * math.pi * (hole_r ** 2) * T
        expected_vol2 = expected_vol1 - hole_vol
        print(f"[Step 2 - Holes] BoundingBox (x,y,z): {bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} | expected unchanged: {L:.2f}, {W:.2f}, {T:.2f}")
        print(f"[Step 2 - Holes] Volume: {s2.Volume():.2f} | expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} | expected: 4 (one per hole)")
        print(f"[Step 2 - Holes] Total faces: {result.faces().size()} (informational)")
        print(f"[Step 2 - Holes] PASS={abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-T)<TOL and (cyl_faces==4)}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Exactly one solid body
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole geometry check: 4 cylindrical faces (one per through-hole)
        assert result.faces("%Cylinder").size() == 4, f"Cylindrical faces: expected 4, got {result.faces('%Cylinder').size()}"
    
        # Volume check (allow small tolerance for kernel differences)
        expected_final_vol = expected_vol1 - hole_vol
        actual_final_vol = solid.Volume()
        rel_err = abs(actual_final_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_final_vol:.3f}, got {actual_final_vol:.3f} (rel err {rel_err:.4f})"
    
        # Hole placement sanity: sample points at hole centers should NOT be inside solid (they're voids)
        # Centers are at (+/-rect_x/2, +/-rect_y/2) in top face workplane coordinates, which match global XY.
        hole_centers = [
            ( rect_x/2,  rect_y/2, 0),
            ( rect_x/2, -rect_y/2, 0),
            (-rect_x/2,  rect_y/2, 0),
            (-rect_x/2, -rect_y/2, 0),
        ]
        for i, p in enumerate(hole_centers):
            inside = solid.isInside(p, tolerance=1e-6)
            assert inside is False, f"Hole center {i} at {p} should be void (isInside expected False, got {inside})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00006578/gpt_generated.stl')
