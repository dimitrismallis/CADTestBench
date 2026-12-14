import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        H = 60.0                      # plate height (global Z)
        W = (2.0 / 3.0) * H           # plate width (global X)
        T = 12.0                      # plate thickness (global Y)
    
        slot_w = 8.0                  # slot width along X
        slot_h = H                    # slot runs full height along Z
    
        TOL = 1e-2
    
        # --- Step 1: Base plate (sketch on XZ, extrude along +Y) ---
        result = cq.Workplane("XZ").rect(W, H).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Base plate] BB (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected=({W:.2f},{T:.2f},{H:.2f})")
        print(f"[Step 1 - Base plate] Volume={s1.Volume():.2f} expected={W*H*T:.2f}")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base plate] PASS={abs(bb1.xlen-W)<TOL and abs(bb1.ylen-T)<TOL and abs(bb1.zlen-H)<TOL}")
    
        # --- Step 2: Cut central slotted groove from +Y face through thickness ---
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(slot_w, slot_h)
            .cutBlind(-(T + 1.0))
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        base_vol = W * H * T
        slot_vol = slot_w * slot_h * T
        expected_vol = base_vol - slot_vol
        print(f"[Step 2 - Slot cut] BB (x,y,z)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected outer=({W:.2f},{T:.2f},{H:.2f})")
        print(f"[Step 2 - Slot cut] Volume={s2.Volume():.2f} expected~={expected_vol:.2f}")
        print(f"[Step 2 - Slot cut] Faces={result.faces().size()} (expected > 6)")
        print(f"[Step 2 - Slot cut] Faces at >Y count={result.faces('>Y').size()} expected=2")
        print(f"[Step 2 - Slot cut] Faces at <Y count={result.faces('<Y').size()} expected=2")
        print(f"[Step 2 - Slot cut] Cylindrical faces={result.faces('%Cylinder').size()} expected=0")
        print(f"[Step 2 - Slot cut] PASS={abs(bb2.xlen-W)<TOL and abs(bb2.ylen-T)<TOL and abs(bb2.zlen-H)<TOL and result.faces('%Cylinder').size()==0}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - W) < TOL, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - T) < TOL, f"Overall Y thickness: expected {T}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Volume check
        vol = final_solid.Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ~{expected_vol}, got {vol}"
    
        # All planar
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Slot splits both Y end faces into two faces
        n_front = result.faces(">Y").size()
        n_back = result.faces("<Y").size()
        assert n_front == 2, f"Front (+Y) face count: expected 2, got {n_front}"
        assert n_back == 2, f"Back (-Y) face count: expected 2, got {n_back}"
    
        # Line intersection checks:
        # At slot center (x=0,z=0), the line along Y should hit 0 faces because it passes entirely through the void.
        faces_hit_void = final_solid.facesIntersectedByLine(
            point=(0.0, -1.0, 0.0),
            axis=(0.0, 1.0, 0.0),
            tol=1e-4
        )
        assert len(faces_hit_void) == 0, f"Slot center line intersection count: expected 0 faces (void), got {len(faces_hit_void)}"
    
        # Away from slot, it should hit 2 faces (enter and exit the slab)
        x_mat = slot_w / 2.0 + 5.0
        faces_hit_mat = final_solid.facesIntersectedByLine(
            point=(x_mat, -1.0, 0.0),
            axis=(0.0, 1.0, 0.0),
            tol=1e-4
        )
        assert len(faces_hit_mat) == 2, f"Material line intersection count: expected 2 faces, got {len(faces_hit_mat)} at x={x_mat}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00996962/gpt_generated.stl')
