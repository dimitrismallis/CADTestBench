import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return (f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}, "
                f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
                f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
                f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        a = 0.747683     # cube side length and prism extrusion length
        b = 0.498375     # prism right-triangle legs (base and height)
    
        # Tolerances
        TOL_BB = 1e-6
        TOL_VOL_REL = 5e-5  # boolean ops can introduce tiny numerical differences
    
        # --- Step 1: Create cube (centered at origin) ---
        cube = cq.Workplane("XY").box(a, a, a, centered=True)
    
        # --- Debug: Step 1 ---
        cube_s = cube.val()
        cube_bb = cube_s.BoundingBox()
        cube_vol = cube_s.Volume()
        exp_cube_vol = a**3
        print("[Step 1 - Cube] BoundingBox:", _bb_info(cube_s))
        print(f"[Step 1 - Cube] Volume: {cube_vol:.12f} | Expected: {exp_cube_vol:.12f}")
        print(f"[Step 1 - Cube] Faces: {cube.faces().size()} | Expected: 6")
        print("[Step 1 - Cube] " +
              ("PASS" if (abs(cube_bb.xlen - a) < 1e-9 and abs(cube_bb.ylen - a) < 1e-9 and abs(cube_bb.zlen - a) < 1e-9)
               else "MISMATCH: cube dims not correct"))
    
        # --- Step 2: Create right triangular prism on YZ, extrude along X ---
        prism_raw = (
            cq.Workplane("YZ")
            .moveTo(0, 0)
            .lineTo(b, 0)
            .lineTo(0, b)
            .close()
            .extrude(a)  # along +X, raw X range [0, a]
        )
    
        # Place prism so it touches cube but does not overlap:
        # - match X span to cube: shift by -a/2
        # - align prism's right-angle edges to cube's max-Y and max-Z edges (planes)
        prism = prism_raw.translate((-a/2, +a/2, +a/2))
    
        # --- Debug: Step 2 ---
        prism_s = prism.val()
        prism_bb = prism_s.BoundingBox()
        prism_vol = prism_s.Volume()
        exp_prism_vol = 0.5 * b * b * a
        print("[Step 2 - Triangular prism] BoundingBox:", _bb_info(prism_s))
        print(f"[Step 2 - Triangular prism] Volume: {prism_vol:.12f} | Expected: {exp_prism_vol:.12f}")
        print(f"[Step 2 - Triangular prism] Faces: {prism.faces().size()} | Expected: 5 (triangular prism)")
        print(f"[Step 2 - Triangular prism] X span vs cube: "
              f"[{prism_bb.xmin:.6f},{prism_bb.xmax:.6f}] vs [{cube_bb.xmin:.6f},{cube_bb.xmax:.6f}]")
        print(f"[Step 2 - Triangular prism] Ymin should equal cube Ymax: {prism_bb.ymin:.6f} vs {cube_bb.ymax:.6f}")
        print(f"[Step 2 - Triangular prism] Zmin should equal cube Zmax: {prism_bb.zmin:.6f} vs {cube_bb.zmax:.6f}")
        print("[Step 2 - Triangular prism] " +
              ("PASS" if (abs(prism_bb.xmin - cube_bb.xmin) < TOL_BB and abs(prism_bb.xmax - cube_bb.xmax) < TOL_BB and
                          abs(prism_bb.ymin - cube_bb.ymax) < TOL_BB and abs(prism_bb.zmin - cube_bb.zmax) < TOL_BB)
               else "MISMATCH: prism not aligned to cube edges as intended"))
    
        # --- Step 3: Combine into one Workplane result containing both touching solids ---
        # NOTE: union() of merely-touching shapes may remain as 2 solids (no volumetric overlap).
        result = cube.union(prism)
    
        # --- Debug: Step 3 ---
        res_s = result.val()
        res_bb = res_s.BoundingBox()
        res_vol = res_s.Volume()
        exp_total_vol_touching = exp_cube_vol + exp_prism_vol  # touch only => no overlap volume
        solids_n = result.solids().size()
        print("[Step 3 - Union/Combine] BoundingBox:", _bb_info(res_s))
        print(f"[Step 3 - Union/Combine] Volume: {res_vol:.12f} | Expected ~ {exp_total_vol_touching:.12f} (cube + prism, no overlap)")
        print(f"[Step 3 - Union/Combine] Solids: {solids_n} | Expected: 2 if only touching (no overlap)")
        print(f"[Step 3 - Union/Combine] Faces: {result.faces().size()} | (can change after boolean)")
        print("[Step 3 - Union/Combine] " +
              ("PASS" if solids_n in (1, 2) else "MISMATCH: unexpected solid count"))
    
        # --- Final object verification ---
        # 1) Cube dimensions
        assert abs(cube_bb.xlen - a) < 1e-9 and abs(cube_bb.ylen - a) < 1e-9 and abs(cube_bb.zlen - a) < 1e-9, (
            f"Cube dims: expected ({a},{a},{a}), got ({cube_bb.xlen},{cube_bb.ylen},{cube_bb.zlen})"
        )
    
        # 2) Prism dimensions
        assert abs(prism_bb.xlen - a) < TOL_BB, f"Prism X length: expected {a}, got {prism_bb.xlen}"
        assert abs(prism_bb.ylen - b) < TOL_BB, f"Prism Y length: expected {b}, got {prism_bb.ylen}"
        assert abs(prism_bb.zlen - b) < TOL_BB, f"Prism Z length: expected {b}, got {prism_bb.zlen}"
    
        # 3) Prism alignment to cube edges (two edges aligned)
        assert abs(prism_bb.xmin - cube_bb.xmin) < TOL_BB and abs(prism_bb.xmax - cube_bb.xmax) < TOL_BB, (
            f"Prism X span alignment: expected [{cube_bb.xmin},{cube_bb.xmax}], got [{prism_bb.xmin},{prism_bb.xmax}]"
        )
        assert abs(prism_bb.ymin - cube_bb.ymax) < TOL_BB, (
            f"Prism Ymin alignment to cube Ymax: expected {cube_bb.ymax}, got {prism_bb.ymin}"
        )
        assert abs(prism_bb.zmin - cube_bb.zmax) < TOL_BB, (
            f"Prism Zmin alignment to cube Zmax: expected {cube_bb.zmax}, got {prism_bb.zmin}"
        )
    
        # 4) Overall bounding box after combining: X unchanged; Y and Z extend by b in + direction
        exp_res_xlen = a
        exp_res_ylen = a + b
        exp_res_zlen = a + b
        assert abs(res_bb.xlen - exp_res_xlen) < TOL_BB, f"Result X length: expected {exp_res_xlen}, got {res_bb.xlen}"
        assert abs(res_bb.ylen - exp_res_ylen) < TOL_BB, f"Result Y length: expected {exp_res_ylen}, got {res_bb.ylen}"
        assert abs(res_bb.zlen - exp_res_zlen) < TOL_BB, f"Result Z length: expected {exp_res_zlen}, got {res_bb.zlen}"
    
        # 5) Volume should be additive (touching only, no overlap)
        rel_err = abs(res_vol - exp_total_vol_touching) / exp_total_vol_touching
        assert rel_err < TOL_VOL_REL, (
            f"Volume: expected ~{exp_total_vol_touching}, got {res_vol}, rel_err={rel_err}"
        )
    
        # 6) Solid count: should be 2 for "touching" solids with no overlap (OCCT won't fuse)
        assert result.solids().size() == 2, f"Solids: expected 2 touching solids, got {result.solids().size()}"
    
        # 7) Sanity: no cylindrical faces (no holes)
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00017291/gpt_generated.stl')
