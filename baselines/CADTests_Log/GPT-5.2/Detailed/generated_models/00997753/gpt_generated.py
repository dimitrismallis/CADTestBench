import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        outer_w = 1.5
        outer_l = 1.5
        outer_f = 0.157235
    
        inner_w = 1.44759
        inner_l = 1.44759
        inner_f = 0.13103
    
        h = 0.655147
        TOL = 1e-4
    
        def rounded_rect_wire(wp: cq.Workplane, w: float, l: float, r: float) -> cq.Workplane:
            # Creates a rounded-rectangle wire by offsetting in then out.
            return wp.rect(w, l).offset2D(-r, kind="intersection").offset2D(r, kind="arc")
    
        # --- Step 1: Outer sketch (rounded square) ---
        outer_profile = rounded_rect_wire(cq.Workplane("XY"), outer_w, outer_l, outer_f)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Outer sketch] Stack size:", outer_profile.size())
        print("[Step 1 - Outer sketch] Wires:", outer_profile.wires().size(), "(expected >=1)")
        print("[Step 1 - Outer sketch] Faces (sketch stage):", outer_profile.faces().size(), "(expected 0)")
        print("[Step 1 - Outer sketch] PASS" if outer_profile.wires().size() >= 1 else "[Step 1 - Outer sketch] MISMATCH: no wire created")
    
        # --- Step 2: Extrude outer profile to height h (0..h) ---
        result = outer_profile.extrude(h)
    
        # --- Debug: Step 2 ---
        outer_solid = result.val()
        bb = outer_solid.BoundingBox()
        print(f"[Step 2 - Outer extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected {outer_w:.6f},{outer_l:.6f},{h:.6f})")
        print(f"[Step 2 - Outer extrude] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f} (expected 0..{h:.6f})")
        print(f"[Step 2 - Outer extrude] Volume: {outer_solid.Volume():.9f}")
        print(f"[Step 2 - Outer extrude] Faces: {result.faces().size()}, Planar: {result.faces('%Plane').size()}")
        print("[Step 2 - Outer extrude] PASS" if (abs(bb.zmin - 0.0) < 1e-6 and abs(bb.zmax - h) < 1e-6) else "[Step 2 - Outer extrude] MISMATCH: unexpected Z placement")
    
        # --- Step 3: Inner sketch on top surface ---
        inner_profile = result.faces(">Z").workplane(centerOption="CenterOfMass")
        inner_profile = rounded_rect_wire(inner_profile, inner_w, inner_l, inner_f)
    
        # --- Debug: Step 3 ---
        print("[Step 3 - Inner sketch] Wires on top workplane:", inner_profile.wires().size(), "(expected >=1)")
        print("[Step 3 - Inner sketch] PASS" if inner_profile.wires().size() >= 1 else "[Step 3 - Inner sketch] MISMATCH: no inner wire created")
    
        # --- Step 4: Cut inner cavity DOWN by full height ---
        result2 = inner_profile.cutBlind(-h)
    
        # --- Debug: Step 4 ---
        cut_solid = result2.val()
        bb2 = cut_solid.BoundingBox()
        print(f"[Step 4 - Cut cavity] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected unchanged {outer_w:.6f},{outer_l:.6f},{h:.6f})")
        print(f"[Step 4 - Cut cavity] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected 0..{h:.6f})")
        print(f"[Step 4 - Cut cavity] Volume: {cut_solid.Volume():.9f} (expected < {outer_solid.Volume():.9f})")
        print(f"[Step 4 - Cut cavity] Faces: {result2.faces().size()}, Planar: {result2.faces('%Plane').size()}")
        print("[Step 4 - Cut cavity] PASS" if cut_solid.Volume() < outer_solid.Volume() else "[Step 4 - Cut cavity] MISMATCH: volume did not decrease (cut failed)")
    
        # --- Step 5: Translate vertically by -h/2 to center about Z=0 ---
        final_result = result2.translate((0, 0, -h / 2.0))
    
        # --- Debug: Step 5 ---
        final_solid = final_result.val()
        bb3 = final_solid.BoundingBox()
        print(f"[Step 5 - Translate] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} (expected {-h/2:.6f}..{h/2:.6f})")
        print(f"[Step 5 - Translate] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 5 - Translate] CenterOfBoundBox: {final_solid.CenterOfBoundBox()}")
        print("[Step 5 - Translate] PASS" if (abs(bb3.zmin + h/2) < 5e-6 and abs(bb3.zmax - h/2) < 5e-6) else "[Step 5 - Translate] MISMATCH: vertical centering not as expected")
    
        # --- Final object verification ---
        obj = final_result.val()
        bb = obj.BoundingBox()
    
        assert final_result.solids().size() == 1, f"Solids: expected 1, got {final_result.solids().size()}"
    
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X size: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_l) < TOL, f"Overall Y size: expected {outer_l}, got {bb.ylen}"
        assert abs(bb.zlen - h) < 1e-6, f"Overall Z size: expected {h}, got {bb.zlen}"
    
        assert abs(bb.zmin + h/2) < 5e-6, f"Z min: expected {-h/2}, got {bb.zmin}"
        assert abs(bb.zmax - h/2) < 5e-6, f"Z max: expected {h/2}, got {bb.zmax}"
    
        ctr_bb = obj.CenterOfBoundBox()
        assert abs(ctr_bb.x) < 5e-6, f"CenterOfBoundBox X: expected ~0, got {ctr_bb.x}"
        assert abs(ctr_bb.y) < 5e-6, f"CenterOfBoundBox Y: expected ~0, got {ctr_bb.y}"
        assert abs(ctr_bb.z) < 5e-6, f"CenterOfBoundBox Z: expected ~0, got {ctr_bb.z}"
    
        # Hollow check: volume reduced
        v_outer = outer_solid.Volume()
        v_final = obj.Volume()
        assert v_final < v_outer, f"Volume: expected final < outer ({v_outer}), got {v_final}"
        assert v_final > 0, f"Volume: expected positive, got {v_final}"
    
        # Planar faces exist
        planar_faces = final_result.faces("%Plane").size()
        assert planar_faces >= 2, f"Planar faces: expected at least 2, got {planar_faces}"
    
        # Center point should be in void
        assert not obj.isInside((0, 0, 0), tolerance=1e-6), "Expected center at mid-height to be hollow, but isInside returned True"
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997753/gpt_generated.stl')
