import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None):
        obj = wp.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids: {solids}, Faces: {faces}, Edges: {edges}")
        print(f"[{tag}] BoundingBox (mm): x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[{tag}] Volume: {vol:.3f} mm^3")
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-3 and abs(bb.ylen - ey) < 1e-3 and abs(bb.zlen - ez) < 1e-3)
            print(f"[{tag}] Expected dims (mm): x={ex:.3f}, y={ey:.3f}, z={ez:.3f}")
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH: overall dims differ from expected'}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        cyl_d = 12.0
        cyl_r = cyl_d / 2.0
        cyl_h = 120.0  # cylinder spans Z in [-60, +60]
    
        hole_d = 10.0  # slightly smaller than cylinder diameter
        hole_r = hole_d / 2.0
    
        # Hole locations within cylinder height range
        z_top = 45.0
        z_bot = -45.0
        y_bot_outer = 3.2
        y_bot_inner = 1.8
    
        # Cutter length along X, centered about X=0 so the hole passes through X=0
        cutter_len_x = cyl_d + 10.0  # 22mm
    
        # --- Step 1: Base cylinder (axis along Z) ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Debug: Step 1 ---
        _print_state("Step 1 - Base cylinder", result, expected_dims=(cyl_d, cyl_d, cyl_h))
        print(f"[Step 1 - Base cylinder] Expected volume: {math.pi * cyl_r**2 * cyl_h:.3f} mm^3")
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 1 - Base cylinder] {'PASS' if result.faces('%Cylinder').size() == 1 else 'MISMATCH: cylinder side face count unexpected'}")
    
        # --- Step 2: Build cutters (radial holes along X), centered about X=0 ---
        def cutter_at(y, z):
            return (
                cq.Workplane("YZ")
                .center(y, z)                    # (Y,Z) on YZ plane
                .circle(hole_r)
                .extrude(cutter_len_x, both=True, combine=False)  # spans [-len/2, +len/2] along X
            )
    
        c_top = cutter_at(0.0, z_top)
        c_bot_outer = cutter_at(y_bot_outer, z_bot)
        c_bot_inner = cutter_at(y_bot_inner, z_bot)
    
        cutters = c_top.union(c_bot_outer).union(c_bot_inner)
    
        # --- Debug: Step 2 ---
        _print_state("Step 2 - Hole cutters (union/compound)", cutters)
        print(f"[Step 2 - Hole cutters (union/compound)] Solids in cutters: {cutters.solids().size()} (expected: 1 or 2 if non-touching)")
        print(f"[Step 2 - Hole cutters (union/compound)] Note: non-touching cutters may remain as multiple solids; cut() still works.")
    
        # --- Step 3: Cut holes from base cylinder ---
        vol_before = result.val().Volume()
        result = result.cut(cutters)
        vol_after = result.val().Volume()
    
        # --- Debug: Step 3 ---
        _print_state("Step 3 - After cutting 3 radial holes", result, expected_dims=(cyl_d, cyl_d, cyl_h))
        print(f"[Step 3 - After cutting 3 radial holes] Volume before: {vol_before:.3f}, after: {vol_after:.3f}, removed: {vol_before - vol_after:.3f}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - After cutting 3 radial holes] Cylindrical faces: {cyl_faces} (expected: > 1)")
        print(f"[Step 3 - After cutting 3 radial holes] {'PASS' if (vol_after < vol_before and cyl_faces > 1) else 'MISMATCH: holes may not have been cut'}")
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - cyl_d) < TOL, f"X size: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Y size: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"Z size: expected {cyl_h}, got {bb.zlen}"
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole centers should be void at X=0 (now guaranteed by both=True cutters)
        for (y, z, name) in [
            (0.0, z_top, "top hole"),
            (y_bot_outer, z_bot, "bottom outer hole"),
            (y_bot_inner, z_bot, "bottom inner hole"),
        ]:
            inside = solid.isInside((0.0, y, z), tolerance=1e-6)
            assert inside is False, f"Containment at {name} center: expected void (not inside), got inside={inside}"
    
        # Must have removed noticeable volume
        base_vol = math.pi * cyl_r**2 * cyl_h
        actual_vol = solid.Volume()
        assert actual_vol < base_vol * 0.98, f"Volume reduction: expected noticeable cut, base={base_vol:.1f}, actual={actual_vol:.1f}"
    
        # Ensure multiple cylindrical faces exist (outer wall + hole walls)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 4, f"Cylindrical faces: expected >= 4 after holes, got {cyl_face_count}"
    
        # Intent: bottom inner hole is closer to center than bottom outer hole
        assert abs(y_bot_inner) < abs(y_bot_outer), (
            f"Bottom inner hole offset: expected |{y_bot_inner}| < |{y_bot_outer}|"
        )
    
        # Sanity: top hole is near top relative to bottom holes
        assert z_top > z_bot, f"Hole Z positions: expected top hole z_top({z_top}) > z_bot({z_bot})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521230/gpt_generated.stl')
