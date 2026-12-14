import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected=None):
        sh = wp.val()
        bb = sh.BoundingBox()
        vol = sh.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
        print(f"[{tag}] Solids={solids}, Faces={faces}, Edges={edges}")
        print(f"[{tag}] BB xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[{tag}] BB xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[{tag}] Volume={vol:.9f}")
        if expected:
            exp_bb = expected.get("bb", None)
            exp_vol = expected.get("vol", None)
            exp_faces = expected.get("faces", None)
            ok = True
            if exp_bb:
                ok = ok and (abs(bb.xlen - exp_bb[0]) < 1e-4) and (abs(bb.ylen - exp_bb[1]) < 1e-4) and (abs(bb.zlen - exp_bb[2]) < 1e-4)
                print(f"[{tag}] Expected BB (x,y,z)=({exp_bb[0]:.6f},{exp_bb[1]:.6f},{exp_bb[2]:.6f})")
            if exp_vol is not None:
                ok = ok and (abs(vol - exp_vol) / (exp_vol if exp_vol != 0 else 1) < 1e-3)
                print(f"[{tag}] Expected Volume≈{exp_vol:.9f}")
            if exp_faces is not None:
                ok = ok and (faces == exp_faces)
                print(f"[{tag}] Expected Faces={exp_faces}")
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH'}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units per prompt)
        L = 0.46077
        W = 0.75
        T = 0.048077
        open_angle_deg = 140.0  # obtuse
    
        plate_vol = L * W * T
    
        # --- Step 1: Left plate with spine edge at x=0 ---
        left = cq.Workplane("XY").box(L, W, T, centered=True).translate((L / 2.0, 0, 0))
    
        # --- Debug: Step 1 ---
        _print_state("Step 1 - Left plate", left, expected={"bb": (L, W, T), "vol": plate_vol, "faces": 6})
        bb1 = left.val().BoundingBox()
        print(f"[Step 1 - Left plate] Spine plane check: xmin={bb1.xmin:.6f} (expected ~0.000000)")
        print(f"[Step 1 - Left plate] {'PASS' if abs(bb1.xmin - 0.0) < 1e-6 else 'MISMATCH: spine not at x=0'}")
    
        # --- Step 2: Right plate rotated about Y axis through origin (hinge/spine line) ---
        right_solid = left.val().rotate((0, 0, 0), (0, 1, 0), open_angle_deg)
        right = cq.Workplane("XY").newObject([right_solid])
    
        # --- Debug: Step 2 ---
        _print_state("Step 2 - Right plate (rotated)", right)
        bb2 = right.val().BoundingBox()
        print(f"[Step 2 - Right plate (rotated)] xmin={bb2.xmin:.6f}, xmax={bb2.xmax:.6f} (expect xmin < 0, xmax ~ 0+)")
        print(f"[Step 2 - Right plate (rotated)] {'PASS' if bb2.xmin < -1e-3 and bb2.xmax > -1e-6 else 'MISMATCH: rotation/hinge looks wrong'}")
    
        # --- Step 3: Union into one open-book solid ---
        result = left.union(right)
    
        # --- Debug: Step 3 ---
        _print_state("Step 3 - Union (open book)", result)
        bb3 = result.val().BoundingBox()
        heuristic_xlen = L * (1.0 + abs(math.cos(math.radians(open_angle_deg))))
        print(f"[Step 3 - Union] xlen observed={bb3.xlen:.6f}, heuristic (rough)={heuristic_xlen:.6f}")
        planar = result.faces("%Plane").size()
        total_faces = result.faces().size()
        print(f"[Step 3 - Union] Planar faces={planar} / total faces={total_faces} (expected all planar)")
        expected_vol = 2.0 * plate_vol
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        print(f"[Step 3 - Union] Volume expected≈{expected_vol:.12f}, actual={actual_vol:.12f}, rel_err={rel_err:.6f}")
        print(f"[Step 3 - Union] {'PASS' if planar == total_faces else 'MISMATCH: non-planar faces present'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        sh = result.val()
        bb = sh.BoundingBox()
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Width along Y unchanged
        assert abs(bb.ylen - W) < 1e-6, f"Overall Y length: expected {W}, got {bb.ylen}"
    
        # All faces planar
        planar = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert planar == total_faces, f"Expected all faces planar, planar={planar}, total={total_faces}"
    
        # Volume approximately 2 plates (allowing boolean tolerance/edge-overlap effects)
        expected_vol = 2.0 * plate_vol
        actual_vol = sh.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Straddle x=0 (open about spine)
        assert bb.xmin < -TOL and bb.xmax > TOL, (
            f"Expected book to straddle x=0; bb.xmin={bb.xmin}, bb.xmax={bb.xmax}"
        )
    
        # Face count for two boxes fused (typically 10)
        assert total_faces == 10, f"Expected 10 faces for two plates fused, got {total_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681053/gpt_generated.stl')
