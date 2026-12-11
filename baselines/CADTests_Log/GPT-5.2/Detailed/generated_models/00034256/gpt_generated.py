import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def _dbg(label: str, wp: cq.Workplane, expect_dims=None, expect_vol=None):
        solid = wp.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = wp.faces().size()
        cyl_faces = wp.faces("%Cylinder").size()
        plane_faces = wp.faces("%Plane").size()
    
        print(f"[{label}] BoundingBox (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})"
              f" mins=({bb.xmin:.6f},{bb.ymin:.6f},{bb.zmin:.6f})"
              f" maxs=({bb.xmax:.6f},{bb.ymax:.6f},{bb.zmax:.6f})")
        print(f"[{label}] Volume={vol:.9f}")
        print(f"[{label}] Faces total={faces}, planar={plane_faces}, cylindrical={cyl_faces}")
    
        if expect_dims is not None:
            ex, ey, ez = expect_dims
            ok = (abs(bb.xlen - ex) < 1e-6 and abs(bb.ylen - ey) < 1e-6 and abs(bb.zlen - ez) < 1e-6)
            print(f"[{label}] Expected dims=({ex:.6f}, {ey:.6f}, {ez:.6f}) -> {'PASS' if ok else 'MISMATCH'}")
        if expect_vol is not None:
            ok = abs(vol - expect_vol) / max(1e-9, abs(expect_vol)) < 1e-3
            print(f"[{label}] Expected volume~{expect_vol:.9f} -> {'PASS' if ok else 'MISMATCH'}")
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 0.75   # base length in X
        W = 0.30   # base width in Y
    
        base_h = 0.15
        total_h_tall = 0.45
        extra_h = total_h_tall - base_h
    
        t = 0.075  # wall thickness
    
        closure_extra = 0.45
        closure_W = W + closure_extra  # wider than U width by 0.45
        closure_thk_x = t
        closure_x_center = (L / 2) - (closure_thk_x / 2)
    
        print("[Step 0 - Params]"
              f" L={L}, W={W}, t={t}, base_h={base_h}, total_h_tall={total_h_tall}, closure_W={closure_W}")
    
        # --- Step 1: U/C-shaped ring footprint open to +X, then add closure rectangle ---
        outer = cq.Sketch().rect(L, W)
        inner = cq.Sketch().rect(L - 2 * t, W - 2 * t)
        ring = cq.Sketch().face(outer, mode="a").face(inner, mode="s")
    
        # Remove +X wall strip to make it "U/C-shaped"
        open_cut = cq.Sketch().rect(t, W).moved(cq.Location(cq.Vector((L / 2) - (t / 2), 0, 0)))
        u_sk = cq.Sketch().face(ring, mode="a").face(open_cut, mode="s")
    
        # Closure rectangle at +X end, centered in Y, wider than U
        closure_sk = cq.Sketch().rect(closure_thk_x, closure_W).moved(
            cq.Location(cq.Vector(closure_x_center, 0, 0))
        )
    
        footprint_sk = cq.Sketch().face(u_sk, mode="a").face(closure_sk, mode="a")
    
        result = cq.Workplane("XY").placeSketch(footprint_sk).extrude(base_h)
    
        # --- Debug: Step 1 ---
        _dbg("Step 1 - Base footprint extruded", result, expect_dims=(L, closure_W, base_h))
        c1 = result.val().Center()
        print(f"[Step 1 - Base footprint extruded] Center (x,y,z)=({c1.x:.9f},{c1.y:.9f},{c1.z:.9f})")
    
        # --- Step 2: Add taller U feature (extrude only u_sk further) ---
        u_solid_add = cq.Workplane("XY").placeSketch(u_sk).extrude(extra_h).translate((0, 0, base_h))
        result = result.union(u_solid_add)
    
        # --- Debug: Step 2 ---
        _dbg("Step 2 - Tall U walls added", result, expect_dims=(L, closure_W, total_h_tall))
        print(f"[Step 2 - Tall U walls added] Solids count={result.solids().size()} (expect 1 after union) "
              f"{'PASS' if result.solids().size()==1 else 'MISMATCH'}")
    
        # --- Step 3: Ensure single solid on stack ---
        result = cq.Workplane("XY").add(result.findSolid())
    
        # --- Debug: Step 3 ---
        _dbg("Step 3 - Single solid output", result, expect_dims=(L, closure_W, total_h_tall))
        c3 = result.val().Center()
        print(f"[Step 3 - Single solid output] Center (x,y,z)=({c3.x:.9f},{c3.y:.9f},{c3.z:.9f})")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - closure_W) < TOL, f"Overall Y length: expected {closure_W}, got {bb.ylen}"
        assert abs(bb.zlen - total_h_tall) < TOL, f"Overall Z height: expected {total_h_tall}, got {bb.zlen}"
    
        c = solid.Center()
        # Y should be symmetric
        assert abs(c.y) < 1e-6, f"Center Y: expected ~0 due to Y symmetry, got {c.y}"
        # X center may be slightly negative due to opening removal vs thin closure; just keep it near 0
        assert abs(c.x) < 0.05, f"Center X: expected near 0 (|x|<0.05), got {c.x}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Tall material exists in U ring at the top (choose point in -X wall)
        test_pt_inside = (-L / 2 + t / 2, 0.0, total_h_tall - 1e-4)
        assert solid.isInside(test_pt_inside, tolerance=1e-6), (
            f"Expected point {test_pt_inside} to be inside tall U wall at top; it is not."
        )
    
        # Central cavity is empty near the top
        test_pt_cavity = (0.0, 0.0, total_h_tall - 1e-4)
        assert not solid.isInside(test_pt_cavity, tolerance=1e-6), (
            f"Expected point {test_pt_cavity} to be outside (in cavity) near the top; but it is inside."
        )
    
        face_count = result.faces().size()
        assert face_count > 6, f"Face count: expected > 6, got {face_count}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00034256/gpt_generated.stl')
