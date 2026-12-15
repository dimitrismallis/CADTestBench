import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, exp_dims=None, exp_vol=None):
        solid = wp.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        verts = wp.vertices().size()
    
        print(f"[{tag}] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[{tag}] Volume: {vol:.9f}")
        print(f"[{tag}] Counts: faces={faces}, edges={edges}, vertices={verts}")
    
        if exp_dims is not None:
            ex, ey, ez = exp_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-6) and (abs(bb.ylen - ey) < 1e-6) and (abs(bb.zlen - ez) < 1e-6)
            print(f"[{tag}] Expected dims: x={ex}, y={ey}, z={ez}")
            print(f"[{tag}] {'PASS' if ok_dims else 'MISMATCH: dimensions wrong'}")
    
        if exp_vol is not None:
            # Use a modest relative tolerance for volume checks (kernel tolerances)
            rel_err = abs(vol - exp_vol) / exp_vol if exp_vol != 0 else abs(vol - exp_vol)
            ok_vol = rel_err < 1e-6
            print(f"[{tag}] Expected volume: {exp_vol:.9f} (rel_err={rel_err:.3e})")
            print(f"[{tag}] {'PASS' if ok_vol else 'MISMATCH: volume wrong'}")
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 1.5
        W = 1.5
        H = 0.0255
    
        cut_L = 0.12
        cut_W = 0.24
    
        # --- Step 1: Create base square plate 1.5 x 1.5 x 0.0255 ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        exp_vol_step1 = L * W * H
        _print_state(
            tag="Step 1 - Base plate",
            wp=result,
            exp_dims=(L, W, H),
            exp_vol=exp_vol_step1
        )
        print(f"[Step 1 - Base plate] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print(f"[Step 1 - Base plate] {'PASS' if result.faces('%Plane').size()==6 else 'MISMATCH: planar face count unexpected'}")
    
        # --- Step 2: Cut centered rectangular window 0.12 x 0.24 through full height ---
        # Use top face workplane, sketch rectangle at center, and cut through all.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        exp_vol_step2 = exp_vol_step1 - (cut_L * cut_W * H)
        _print_state(
            tag="Step 2 - Center window cut",
            wp=result,
            exp_dims=(L, W, H),
            exp_vol=exp_vol_step2
        )
        print(f"[Step 2 - Center window cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        # For a rectangular through-window in a plate: still only planar faces, but count increases from 6 to 10
        # (adds 4 internal vertical faces).
        print(f"[Step 2 - Center window cut] Planar faces: {result.faces('%Plane').size()} (expected: 10)")
        ok_plane = (result.faces('%Plane').size() == 10)
        print(f"[Step 2 - Center window cut] {'PASS' if ok_plane else 'MISMATCH: planar face count unexpected'}")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z: expected {H}, got {bb.zlen}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume matches base minus cutout
        expected_vol = L * W * H - cut_L * cut_W * H
        assert abs(vol - expected_vol) < 1e-7, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face type checks
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == 10, (
            f"Planar faces: expected 10 (6 outer + 4 inner walls), got {result.faces('%Plane').size()}"
        )
    
        # Centering/symmetry sanity checks: center of bounding box should be at origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox: expected near (0,0,0), got ({cbb.x}, {cbb.y}, {cbb.z})"
        )
    
        # Check that the window exists by verifying a point in the cutout is NOT inside,
        # while a point near the edge IS inside.
        assert not solid.isInside((0, 0, 0)), "Cutout check: expected center point (0,0,0) to be empty (not inside)"
        assert solid.isInside((L/2 - 1e-3, 0, 0)), "Material check: expected near outer edge to be inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00037161/gpt_generated.stl')
