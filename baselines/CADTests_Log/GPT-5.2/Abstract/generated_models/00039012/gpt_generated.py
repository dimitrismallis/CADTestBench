import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        solid = wp.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = wp.faces().size()
        cyl_faces = wp.faces("%Cylinder").size()
        plane_faces = wp.faces("%Plane").size()
    
        print(
            f"[{tag}] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f} "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
        print(f"[{tag}] Volume: {vol:.3f}")
        print(f"[{tag}] Faces: total={faces}, planar={plane_faces}, cylindrical={cyl_faces}")
    
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-2) and (abs(bb.ylen - ey) < 1e-2) and (abs(bb.zlen - ez) < 1e-2)
            print(f"[{tag}] Expected dims: x={ex:.3f}, y={ey:.3f}, z={ez:.3f} -> {'PASS' if ok else 'MISMATCH'}")
        if expected_vol is not None:
            ok = abs(vol - expected_vol) / max(1.0, expected_vol) < 0.02
            print(f"[{tag}] Expected volume: {expected_vol:.3f} -> {'PASS' if ok else 'MISMATCH'}")
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        pipe_len = 60.0
        r_outer_pipe = 15.0
        r_inner = 12.5
    
        flange_thk = 1.0          # thin flange thickness
        r_outer_flange = 22.0     # flange outer radius
    
        print("[Params] pipe_len=", pipe_len, "r_outer_pipe=", r_outer_pipe, "r_inner=", r_inner,
              "flange_thk=", flange_thk, "r_outer_flange=", r_outer_flange)
    
        # --- Step 1: Outer cylinder (positive extrusion) ---
        result = cq.Workplane("XY").circle(r_outer_pipe).extrude(pipe_len)
    
        # --- Debug: Step 1 ---
        expected_vol_step1 = math.pi * (r_outer_pipe ** 2) * pipe_len
        _print_state(
            "Step 1 - Outer cylinder extrude",
            result,
            expected_dims=(2 * r_outer_pipe, 2 * r_outer_pipe, pipe_len),
            expected_vol=expected_vol_step1
        )
    
        # --- Step 2: Inner cut to hollow pipe (negative operation) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r_inner).cutThruAll()
    
        # --- Debug: Step 2 ---
        expected_vol_step2 = math.pi * ((r_outer_pipe ** 2) - (r_inner ** 2)) * pipe_len
        _print_state(
            "Step 2 - Inner cut (hollow pipe)",
            result,
            expected_dims=(2 * r_outer_pipe, 2 * r_outer_pipe, pipe_len),
            expected_vol=expected_vol_step2
        )
    
        # --- Step 3: Add thin flange on top ---
        # 3a) Outer flange cylinder extrude (positive)
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r_outer_flange).extrude(flange_thk)
    
        # --- Debug: Step 3a ---
        expected_vol_step3a = expected_vol_step2 + math.pi * (r_outer_flange ** 2) * flange_thk
        _print_state(
            "Step 3a - Flange outer extrude",
            result,
            expected_dims=(2 * r_outer_flange, 2 * r_outer_flange, pipe_len + flange_thk),
            expected_vol=expected_vol_step3a
        )
    
        # 3b) Cut inner hole through just the flange thickness.
        # Use top face (now at z=pipe_len+flange_thk) and cut DOWN by flange_thk.
        # In CadQuery, cutBlind uses distance along the workplane normal; using a negative
        # value ensures the cut goes into the part from the top face.
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(r_inner)
            .cutBlind(-flange_thk)
        )
    
        # --- Debug: Step 3b ---
        expected_vol_final = expected_vol_step2 + math.pi * ((r_outer_flange ** 2) - (r_inner ** 2)) * flange_thk
        _print_state(
            "Step 3b - Flange inner cut (final)",
            result,
            expected_dims=(2 * r_outer_flange, 2 * r_outer_flange, pipe_len + flange_thk),
            expected_vol=expected_vol_final
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - (2 * r_outer_flange)) < TOL, f"X size: expected {2*r_outer_flange}, got {bb.xlen}"
        assert abs(bb.ylen - (2 * r_outer_flange)) < TOL, f"Y size: expected {2*r_outer_flange}, got {bb.ylen}"
        assert abs(bb.zlen - (pipe_len + flange_thk)) < TOL, f"Z size: expected {pipe_len+flange_thk}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at z=0: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (pipe_len + flange_thk)) < TOL, f"Top at z={pipe_len+flange_thk}: got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.02, (
            f"Volume mismatch: expected ~{expected_vol_final:.3f}, got {actual_vol:.3f}"
        )
    
        # Cylindrical faces (outer pipe, inner bore, outer flange)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Expected at least 3 cylindrical faces, got {cyl_faces}"
    
        # Bore should be hollow: centerline point should be outside material
        assert not solid.isInside((0, 0, pipe_len * 0.5), tolerance=1e-6), (
            "Centerline point inside solid, but pipe should be hollow"
        )
    
        # Wall point should be inside material
        mid_r = (r_inner + r_outer_pipe) / 2
        assert solid.isInside((mid_r, 0, pipe_len * 0.5), tolerance=1e-6), (
            "Point in pipe wall not inside solid; wall seems missing"
        )
    
        # Flange-only ring region should be solid near the top
        flange_mid_r = (r_outer_pipe + r_outer_flange) / 2
        assert solid.isInside((flange_mid_r, 0, pipe_len + flange_thk * 0.5), tolerance=1e-6), (
            "Point in flange ring not inside solid; flange seems missing"
        )
    
        # Ensure the flange inner hole is actually open: point at r=0 near top should be void
        assert not solid.isInside((0, 0, pipe_len + flange_thk * 0.5), tolerance=1e-6), (
            "Point inside flange bore is solid; flange inner cut likely failed"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00039012/gpt_generated.stl')
