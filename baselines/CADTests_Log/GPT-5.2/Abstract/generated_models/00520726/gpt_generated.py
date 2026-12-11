import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm) - scaled "Lego-like" but not exact Lego spec
        s = 8.0                 # square side
        h = 1.9 * s             # elongated height ~ almost twice side
        t = 1.2                 # wall thickness for hollow body
        stud_h = h / 7.0        # stud height ~ 1/7 of body height
        stud_r = 2.4            # stud radius (diam ~4.8mm), reasonable for an 8mm square
    
        # --- Step 1: Extrude a square to create elongated body ---
        result = cq.Workplane("XY").rect(s, s).extrude(h)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = s * s * h
        print("[Step 1 - Base extrude] BoundingBox lens (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} (expected ~ {s:.3f}, {s:.3f}, {h:.3f})")
        print(f"[Step 1 - Base extrude] BoundingBox zmin/zmax: {bb1.zmin:.3f} .. {bb1.zmax:.3f} (expected 0 .. {h:.3f})")
        print(f"[Step 1 - Base extrude] Volume: {vol1:.3f} (expected {expected_vol1:.3f})")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base extrude] "
              f"{'PASS' if (abs(bb1.xlen-s)<1e-3 and abs(bb1.ylen-s)<1e-3 and abs(bb1.zlen-h)<1e-3 and abs(bb1.zmin-0)<1e-3) else 'MISMATCH: dimensions or placement off'}")
    
        # --- Step 2: Hollow out while keeping the top of the extruded square (open top) ---
        # Remove the top face, then shell inward to create walls and a bottom.
        result = result.faces(">Z").shell(-t)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        inner_s = s - 2 * t
        inner_h = h - t  # approximate cavity height (top open, bottom thickness ~t)
        cavity_vol_approx = max(inner_s, 0) * max(inner_s, 0) * max(inner_h, 0)
        expected_vol2_approx = expected_vol1 - cavity_vol_approx
        print("[Step 2 - Shell hollow] BoundingBox lens (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} (expected unchanged ~ {s:.3f}, {s:.3f}, {h:.3f})")
        print(f"[Step 2 - Shell hollow] BoundingBox zmin/zmax: {bb2.zmin:.3f} .. {bb2.zmax:.3f} (expected 0 .. {h:.3f})")
        print(f"[Step 2 - Shell hollow] Volume: {vol2:.3f} (approx expected {expected_vol2_approx:.3f})")
        print(f"[Step 2 - Shell hollow] Faces: {result.faces().size()} (should be > 6 due to interior faces)")
        print(f"[Step 2 - Shell hollow] Planar faces: {result.faces('%Plane').size()} (expected all planar here)")
        print("[Step 2 - Shell hollow] "
              f"{'PASS' if (abs(bb2.xlen-s)<1e-3 and abs(bb2.ylen-s)<1e-3 and abs(bb2.zlen-h)<1e-3 and abs(bb2.zmin-0)<1e-3) else 'MISMATCH: outer dimensions changed'}")
    
        # --- Step 3: Add stud on top (extrude a circle upward) ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(stud_r)
            .extrude(stud_h)
        )
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        stud_vol = math.pi * (stud_r ** 2) * stud_h
        expected_vol3_approx = vol2 + stud_vol
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        print("[Step 3 - Stud] BoundingBox lens (x,y,z): "
              f"{bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f} (expected zlen ~ {h+stud_h:.3f})")
        print(f"[Step 3 - Stud] BoundingBox zmin/zmax: {bb3.zmin:.3f} .. {bb3.zmax:.3f} (expected 0 .. {h+stud_h:.3f})")
        print(f"[Step 3 - Stud] Volume: {vol3:.3f} (approx expected {expected_vol3_approx:.3f})")
        print(f"[Step 3 - Stud] Cylindrical faces: {cyl_faces} (expected >= 1 from stud)")
        print(f"[Step 3 - Stud] Circular edges: {circ_edges} (expected >= 2 from stud top/bottom circles)")
        print("[Step 3 - Stud] "
              f"{'PASS' if (abs(bb3.zmin-0)<1e-3 and abs(bb3.zmax-(h+stud_h))<1e-3) else 'MISMATCH: overall height or placement not as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-2
    
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
    
        # Overall size checks (and placement checks)
        assert abs(bb.xlen - s) < TOL, f"Overall X size: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - s) < TOL, f"Overall Y size: expected {s}, got {bb.ylen}"
        assert abs(bb.zlen - (h + stud_h)) < TOL, f"Overall Z size: expected {h+stud_h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (h + stud_h)) < TOL, f"Overall Z max: expected {h+stud_h}, got {bb.zmax}"
    
        # Centering in X/Y (should be centered); Z will be >0 due to +Z extrusion
        ctr = final.Center()
        assert abs(ctr.x) < TOL, f"Center X: expected ~0, got {ctr.x}"
        assert abs(ctr.y) < TOL, f"Center Y: expected ~0, got {ctr.y}"
    
        # Feature presence
        assert result.faces("%Cylinder").size() >= 1, (
            f"Cylindrical faces: expected >= 1 (stud), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (approx; allow tolerance because shell volume isn't exact in our simple estimate)
        inner_s = s - 2 * t
        inner_h = h - t
        cavity_vol_approx = max(inner_s, 0) * max(inner_s, 0) * max(inner_h, 0)
        expected_vol_shell_approx = (s * s * h) - cavity_vol_approx
        expected_vol_approx = expected_vol_shell_approx + (math.pi * (stud_r ** 2) * stud_h)
        rel_err = abs(vol - expected_vol_approx) / max(expected_vol_approx, 1e-9)
        assert rel_err < 0.25, (
            f"Volume: expected approx {expected_vol_approx:.3f}, got {vol:.3f} (rel err {rel_err:.3f})"
        )
    
        # Confirm it is hollow: point near center should be in cavity (outside solid).
        cavity_test_pt = (0, 0, (h - t) * 0.9)  # below rim, above bottom thickness
        inside_cavity = final.isInside(cavity_test_pt, tolerance=1e-6)
        assert inside_cavity is False, (
            f"Hollow check: expected point {cavity_test_pt} to be in cavity (outside solid), "
            f"but isInside returned {inside_cavity}"
        )
    
        # Confirm bottom exists: point at center just above zmin should be inside solid (bottom thickness region)
        bottom_pt = (0, 0, bb.zmin + t * 0.5)
        inside_bottom = final.isInside(bottom_pt, tolerance=1e-6)
        assert inside_bottom is True, (
            f"Bottom check: expected point {bottom_pt} to be inside solid (bottom), but isInside returned {inside_bottom}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520726/gpt_generated.stl')
