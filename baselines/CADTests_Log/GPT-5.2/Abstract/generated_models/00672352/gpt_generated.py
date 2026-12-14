import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 60.0   # length in X
        W = 40.0   # width in Y
        T = 3.0    # "marginal" extrusion thickness in Z (thin)
        hole_d = 4.0
        edge_margin = 5.0  # offset from the top-right corner edges
    
        # --- Step 1: Sketch rectangle and extrude marginally ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * W * T
        faces1 = result.faces().size()
        print(f"[Step 1 - Base extrude] BoundingBox (x,y,z)=({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base extrude] Volume={vol1:.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base extrude] Faces={faces1} expected=6")
        print(f"[Step 1 - Base extrude] "
              f"{'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-T)<1e-6 and abs(vol1-expected_vol1)/expected_vol1<1e-6) else 'MISMATCH: base dims/volume'}")
    
        # --- Step 2: Circular hole in the top-right corner (through hole) ---
        hole_x = L/2 - edge_margin
        hole_y = W/2 - edge_margin
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x, hole_y)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cyl_faces = result.faces("%Cylinder").size()
        expected_hole_vol = math.pi * (hole_d / 2.0) ** 2 * T
        expected_vol2 = expected_vol1 - expected_hole_vol
    
        # count circular edges on top face (outer perimeter has 4 lines, hole adds one circle)
        top_circ_edges = result.faces(">Z").edges("%Circle").size()
    
        print(f"[Step 2 - Corner hole] BoundingBox (x,y,z)=({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Corner hole] Volume={vol2:.2f} expected~={expected_vol2:.2f} (base - cylindrical hole)")
        print(f"[Step 2 - Corner hole] Cylindrical faces={cyl_faces} expected=1 (one through-hole wall)")
        print(f"[Step 2 - Corner hole] Top-face circular edges={top_circ_edges} expected=1 (hole rim)")
        print(f"[Step 2 - Corner hole] "
              f"{'PASS' if (abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-T)<1e-6 and cyl_faces>=1 and top_circ_edges==1) else 'MISMATCH: hole or dims'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall X size: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y size: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z size: expected {T}, got {bb.zlen}"
    
        # Still one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole presence: one cylindrical face for the hole wall
        cyl = result.faces("%Cylinder").size()
        assert cyl == 1, f"Cylindrical faces: expected 1 for a single through-hole wall, got {cyl}"
    
        # Top face should have exactly one circular edge (the hole rim)
        top_circ = result.faces(">Z").edges("%Circle").size()
        assert top_circ == 1, f"Top-face circular edges: expected 1 (hole rim), got {top_circ}"
    
        # Validate hole diameter by checking the radius of that circular edge's bounding box
        # (For a circle edge in XY plane, bbox xlen ~= 2r and ylen ~= 2r)
        circ_edge = result.faces(">Z").edges("%Circle").val()
        ebb = circ_edge.BoundingBox()
        measured_d = (ebb.xlen + ebb.ylen) / 2.0
        assert abs(measured_d - hole_d) < 1e-3, f"Hole diameter: expected {hole_d}, got {measured_d} (from circular edge bbox)"
    
        # Volume check (allow small tolerance)
        vol = s.Volume()
        expected_vol = (L * W * T) - (math.pi * (hole_d / 2.0) ** 2 * T)
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {vol:.3f} (rel err {rel_err:.3%})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672352/gpt_generated.stl')
