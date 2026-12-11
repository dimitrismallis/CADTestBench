import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _make_wp_from_shape(shape) -> cq.Workplane:
        # Wrap a Shape (Solid/Compound/etc.) into a Workplane for consistent querying
        return cq.Workplane("XY").newObject([shape])
    
    def _dbg(wp: cq.Workplane, label: str, expected_bb=None, expected_vol=None):
        shp = wp.val()
        bb = shp.BoundingBox()
        vol = shp.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{label}] Solids: {solids}, Faces: {faces}, Edges: {edges}")
        print(
            f"[{label}] BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, "
            f"zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
        print(f"[{label}] Volume: {vol:.3f}")
    
        pass_dim = True
        pass_vol = True
        if expected_bb is not None:
            ex, ey, ez = expected_bb
            pass_dim = (abs(bb.xlen - ex) < 1e-3 and abs(bb.ylen - ey) < 1e-3 and abs(bb.zlen - ez) < 1e-3)
            print(f"[{label}] Expected BB lens: x={ex:.3f}, y={ey:.3f}, z={ez:.3f}")
        if expected_vol is not None:
            pass_vol = abs(vol - expected_vol) / max(expected_vol, 1e-9) < 1e-4
            print(f"[{label}] Expected Volume: {expected_vol:.3f}")
    
        print(f"[{label}] {'PASS' if (pass_dim and pass_vol) else 'MISMATCH: dims/volume not as expected'}")
    
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # Parameters
        cube_side = 40.0
        cube_vol = cube_side ** 3
    
        # Prism: volume = cube/4
        prism_len = cube_side
        tri_leg = cube_side / math.sqrt(2.0)          # right isosceles legs
        prism_vol = 0.5 * tri_leg * tri_leg * prism_len
    
        # --- Step 1: Large cube ---
        cube = cq.Workplane("XY").box(cube_side, cube_side, cube_side, centered=True)
    
        # --- Debug: Step 1 ---
        _dbg(cube, "Step 1 - Cube", expected_bb=(cube_side, cube_side, cube_side), expected_vol=cube_vol)
        print(
            f"[Step 1 - Cube] Expected faces=6 (box). Actual faces={cube.faces().size()} "
            f"{'PASS' if cube.faces().size()==6 else 'MISMATCH'}"
        )
    
        # --- Step 2: Right triangular prism (local) ---
        prism_local = (
            cq.Workplane("YZ")
            .polyline([(0, 0), (tri_leg, 0), (0, tri_leg)])
            .close()
            .extrude(prism_len, combine=False)
        )
    
        # --- Debug: Step 2 ---
        _dbg(prism_local, "Step 2 - Prism (local)", expected_bb=(prism_len, tri_leg, tri_leg), expected_vol=prism_vol)
        print(
            f"[Step 2 - Prism (local)] Faces expected=5, actual={prism_local.faces().size()} "
            f"{'PASS' if prism_local.faces().size()==5 else 'MISMATCH'}"
        )
    
        # --- Step 3: Position prism to touch cube and align edges ---
        # Touch at plane x=+cube_side/2 and align prism edge (y=0,z=0 line) to cube edge on that face.
        prism = prism_local.translate((cube_side / 2.0, -cube_side / 2.0, cube_side / 2.0))
    
        # --- Debug: Step 3 ---
        _dbg(prism, "Step 3 - Prism (positioned)")
        prism_bb = prism.val().BoundingBox()
        print(
            f"[Step 3 - Prism (positioned)] Expect prism xmin ~ {cube_side/2:.3f}. Actual xmin={prism_bb.xmin:.3f} "
            f"{'PASS' if abs(prism_bb.xmin - cube_side/2.0) < TOL else 'MISMATCH'}"
        )
    
        # --- Step 4: Build a compound containing both solids (touching solids may not fuse) ---
        comp = cq.Compound.makeCompound([cube.val(), prism.val()])
        result = _make_wp_from_shape(comp)
    
        # --- Debug: Step 4 ---
        expected_total_vol = cube_vol + prism_vol
        expected_bb = (cube_side + prism_len, cube_side, cube_side / 2.0 + tri_leg + cube_side / 2.0)  # x, y, z lens
        _dbg(result, "Step 4 - Compound result", expected_bb=expected_bb, expected_vol=expected_total_vol)
    
        # --- Final object verification ---
        combined = result.val()
        bb = combined.BoundingBox()
    
        # Must have 2 solids
        assert result.solids().size() == 2, f"Expected 2 solids in compound, got {result.solids().size()}"
    
        # Prism volume is 1/4 cube volume
        assert abs(prism_vol - cube_vol / 4.0) / (cube_vol / 4.0) < 1e-9, (
            f"Prism volume ratio wrong: expected {cube_vol/4.0:.6f}, got {prism_vol:.6f}"
        )
    
        # Total volume additive (touching only, no overlap)
        assert abs(combined.Volume() - expected_total_vol) / expected_total_vol < 1e-4, (
            f"Total volume expected ~{expected_total_vol:.3f}, got {combined.Volume():.3f}"
        )
    
        # Bounding box exact expectations from known placement
        assert abs(bb.xmin - (-cube_side / 2.0)) < TOL, f"bb.xmin expected {-cube_side/2.0:.3f}, got {bb.xmin:.3f}"
        assert abs(bb.xmax - (cube_side / 2.0 + prism_len)) < TOL, (
            f"bb.xmax expected {(cube_side/2.0 + prism_len):.3f}, got {bb.xmax:.3f}"
        )
        assert abs(bb.ymin - (-cube_side / 2.0)) < TOL, f"bb.ymin expected {-cube_side/2.0:.3f}, got {bb.ymin:.3f}"
        assert abs(bb.ymax - (cube_side / 2.0)) < TOL, f"bb.ymax expected {cube_side/2.0:.3f}, got {bb.ymax:.3f}"
        assert abs(bb.zmin - (-cube_side / 2.0)) < TOL, f"bb.zmin expected {-cube_side/2.0:.3f}, got {bb.zmin:.3f}"
        assert abs(bb.zmax - (cube_side / 2.0 + tri_leg)) < TOL, (
            f"bb.zmax expected {(cube_side/2.0 + tri_leg):.3f}, got {bb.zmax:.3f}"
        )
    
        # Touching condition: prism xmin equals cube xmax
        cube_bb = cube.val().BoundingBox()
        prism_pos_bb = prism.val().BoundingBox()
        assert abs(prism_pos_bb.xmin - cube_bb.xmax) < TOL, (
            f"Touch plane mismatch: prism xmin {prism_pos_bb.xmin:.3f} vs cube xmax {cube_bb.xmax:.3f}"
        )
    
        # Edge alignment check (point on aligned edge should be on/in combined;
        # point slightly outside in -Y should be outside)
        mid_x = cube_side / 2.0 + prism_len / 2.0
        edge_pt = (mid_x, -cube_side / 2.0, cube_side / 2.0)
        outside_pt = (mid_x, -cube_side / 2.0 - 0.5, cube_side / 2.0)
        assert combined.isInside(edge_pt, tolerance=1e-6), f"Aligned edge point should be inside/on: {edge_pt}"
        assert not combined.isInside(outside_pt, tolerance=1e-6), f"Outside point should be outside: {outside_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00017291/gpt_generated.stl')
