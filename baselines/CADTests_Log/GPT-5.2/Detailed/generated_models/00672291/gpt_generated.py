import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_solid_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_volume=None):
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
    
        print(f"[{tag}] BoundingBox (xlen,ylen,zlen)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f})")
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-6 and abs(bb.ylen - ey) < 1e-6 and abs(bb.zlen - ez) < 1e-6)
            print(f"[{tag}] Expected dims=({ex:.6f},{ey:.6f},{ez:.6f}) -> {'PASS' if ok else 'MISMATCH'}")
    
        print(f"[{tag}] Volume={vol:.9f}")
        if expected_volume is not None:
            okv = abs(vol - expected_volume) / max(1e-12, expected_volume) < 1e-6
            print(f"[{tag}] Expected volume={expected_volume:.9f} -> {'PASS' if okv else 'MISMATCH'}")
    
        print(f"[{tag}] Solids={wp.solids().size()}, Faces={wp.faces().size()}, Edges={wp.edges().size()}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.75     # main body length (X)
        W = 0.015    # main body width; interpreted as extrusion thickness (Z)
        H = 0.3      # main body height in sketch (Y)
    
        ext_w = 0.15 # top extension width in sketch direction (Y segment at top)
        ext_h = W    # top extension height equals main body's width; interpreted as X-length of extension
    
        # --- Step 1: Sketch L-shape as a single closed wire on XY ---
        # L profile = big rectangle (L x H) minus top-left notch (ext_h x ext_w)
        # CCW outline:
        # (0,0) -> (L,0) -> (L,H) -> (ext_h,H) -> (ext_h,H-ext_w) -> (0,H-ext_w) -> close
        profile2d = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(L, 0)
            .lineTo(L, H)
            .lineTo(ext_h, H)
            .lineTo(ext_h, H - ext_w)
            .lineTo(0, H - ext_w)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile2d.val()
        bb_w = wire.BoundingBox()
        print(f"[Step 1 - 2D L-profile wire] BoundingBox (xlen,ylen,zlen)=({bb_w.xlen:.6f},{bb_w.ylen:.6f},{bb_w.zlen:.6f})")
        print(f"[Step 1 - 2D L-profile wire] Expected in-plane xlen={L:.6f}, ylen={H:.6f}, zlen~0")
        print(f"[Step 1 - 2D L-profile wire] Edges={profile2d.edges().size()} (expected: 6)")
        print(f"[Step 1 - 2D L-profile wire] {'PASS' if abs(bb_w.xlen-L)<1e-6 and abs(bb_w.ylen-H)<1e-6 else 'MISMATCH'}")
    
        # --- Step 2: Extrude the sketch to form the 3D bracket ---
        result = profile2d.extrude(W)
    
        # --- Debug: Step 2 ---
        expected_area = (L * H) - (ext_h * ext_w)
        expected_vol = expected_area * W
        _print_solid_state(
            "Step 2 - Extruded bracket",
            result,
            expected_dims=(L, H, W),
            expected_volume=expected_vol
        )
        print(f"[Step 2 - Extruded bracket] Expected cross-section area={expected_area:.9f}")
        print(f"[Step 2 - Extruded bracket] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Extruded bracket] Planar faces={result.faces('%Plane').size()} (expected: 8 for an L-extrusion)")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Y height: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - W) < TOL, f"Z thickness: expected {W}, got {bb.zlen}"
    
        # Volume check
        actual_vol = solid.Volume()
        expected_area = (L * H) - (ext_h * ext_w)
        expected_vol = expected_area * W
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces().size() == 8, f"Total faces: expected 8, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 8, f"Planar faces: expected 8, got {result.faces('%Plane').size()}"
    
        # Removed corner check: point in the missing top-left region should be outside
        removed_pt = (ext_h * 0.5, H - ext_w * 0.5, W * 0.5)
        assert not solid.isInside(removed_pt, tolerance=1e-9), f"Removed corner point should be outside: {removed_pt}"
    
        # Main body point should be inside
        inside_pt = (L * 0.5, H * 0.5, W * 0.5)
        assert solid.isInside(inside_pt, tolerance=1e-9), f"Main body point should be inside: {inside_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672291/gpt_generated.stl')
