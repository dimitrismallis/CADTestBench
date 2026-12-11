import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def _stats(wp: cq.Workplane, label: str, expected_dims=None, expected_vol=None):
        shp = wp.val()
        bb = shp.BoundingBox()
        print(f"{label} BoundingBox (x,y,z): {bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}")
        if expected_dims:
            ex, ey, ez = expected_dims
            print(f"{label} Expected (x,y,z): {ex:.6f}, {ey:.6f}, {ez:.6f}")
        vol = shp.Volume()
        print(f"{label} Volume: {vol:.9f}" + (f" (expected {expected_vol:.9f})" if expected_vol is not None else ""))
        print(f"{label} Faces: {wp.faces().size()}, Edges: {wp.edges().size()}, Solids: {wp.solids().size()}")
        if expected_dims:
            ok = (abs(bb.xlen-expected_dims[0]) < 1e-5 and abs(bb.ylen-expected_dims[1]) < 1e-5 and abs(bb.zlen-expected_dims[2]) < 1e-5)
            print(f"{label} {'PASS' if ok else 'MISMATCH: dims'}")
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 0.337772
        W = 0.75
        H = 0.021792
        m = 0.01816
        u_extrude = H  # "small amount"
    
        inner_L = L - 2*m
        inner_W = W - m
        cut_center_y = -m/2
    
        TOL = 1e-5
    
        # --- Step 1: Base ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        _stats(result, "[Step 1 - Base]", expected_dims=(L, W, H), expected_vol=L*W*H)
        print(f"[Step 1 - Base] {'PASS' if result.faces().size()==6 else 'MISMATCH: face count'}")
    
        # --- Step 2: Cut U-void through all from top ---
        removed_vol = inner_L * inner_W * H
        expected_vol2 = L*W*H - removed_vol
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_center_y)
            .rect(inner_L, inner_W)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        _stats(result, "[Step 2 - Cut U-void]", expected_dims=(L, W, H), expected_vol=expected_vol2)
        print(f"[Step 2 - Cut U-void] {'PASS' if result.faces().size()>6 else 'MISMATCH: cut not applied'}")
    
        # --- Step 3: Extrude U-profile on a fresh plane at z=+H/2, then union ---
        u_area = (L*W) - (inner_L*inner_W)
        expected_vol3 = expected_vol2 + u_area*u_extrude
        expected_z3 = H + u_extrude
    
        u_sketch = (
            cq.Sketch()
            .rect(L, W)                       # outer centered at (0,0)
            .push([(0, cut_center_y)])        # inner void shifted in -Y
            .rect(inner_L, inner_W, mode="s")
        )
    
        u_add = (
            cq.Workplane("XY", origin=(0, 0, H/2))  # top of base
            .placeSketch(u_sketch)
            .extrude(u_extrude, combine=False)
        )
    
        result = result.union(u_add)
    
        # --- Debug: Step 3 ---
        _stats(result, "[Step 3 - Extrude U]", expected_dims=(L, W, expected_z3), expected_vol=expected_vol3)
        print(f"[Step 3 - Extrude U] {'PASS' if result.solids().size()==1 else 'MISMATCH: solid count'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z3) < TOL, f"Overall Z height: expected {expected_z3}, got {bb.zlen}"
    
        v = solid.Volume()
        rel_err = abs(v - expected_vol3) / expected_vol3
        assert rel_err < 1e-3, f"Volume mismatch: expected {expected_vol3}, got {v} (rel_err={rel_err})"
    
        # Opening void check near -Y side (inside inner void) at base region
        z_probe_base = -expected_z3/2 + 0.5*H
        probe_void = (0, -W/2 + 0.5*m, z_probe_base)
        assert not solid.isInside(probe_void, tolerance=1e-6), (
            f"Expected void at opening point {probe_void}, but point is inside solid"
        )
    
        # Material check near +Y top bar region
        probe_solid = (0, +W/2 - 0.5*m, 0.0)
        assert solid.isInside(probe_solid, tolerance=1e-6), (
            f"Expected solid at top bar point {probe_solid}, but point is not inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672098/gpt_generated.stl')
