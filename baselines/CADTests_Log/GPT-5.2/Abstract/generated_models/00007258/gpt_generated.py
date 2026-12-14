import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm) - long (X), tall (Z), narrow (Y)
        L = 120.0  # length in X
        W = 20.0   # width in Y (narrow)
        H = 60.0   # height in Z (tall)
    
        TOL = 1e-6
    
        # --- Step 1: Create rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        faces_count = result.faces().size()
        edges_count = result.edges().size()
        verts_count = result.vertices().size()
    
        print(f"[Step 1 - Box] BoundingBox (x,y,z): {bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f} mm")
        print(f"[Step 1 - Box] Expected dims (L,W,H): {L:.3f}, {W:.3f}, {H:.3f} mm")
        print(f"[Step 1 - Box] Volume: {vol:.3f} mm^3 | Expected: {expected_vol:.3f} mm^3")
        print(f"[Step 1 - Box] Faces: {faces_count} (expected 6), Edges: {edges_count} (expected 12), Vertices: {verts_count} (expected 8)")
        dims_ok = (abs(bb.xlen - L) < 1e-3 and abs(bb.ylen - W) < 1e-3 and abs(bb.zlen - H) < 1e-3)
        topo_ok = (faces_count == 6 and edges_count == 12 and verts_count == 8)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-6
        proportion_ok = (bb.xlen > bb.zlen > bb.ylen)
        print(f"[Step 1 - Box] {'PASS' if (dims_ok and topo_ok and vol_ok and proportion_ok) else 'MISMATCH: dims/topology/volume/proportions'}")
        print(f"[Step 1 - Box] Proportions (X>Z>Y): actual {bb.xlen:.3f} > {bb.zlen:.3f} > {bb.ylen:.3f}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Dimensional checks
        assert abs(bb.xlen - L) < 1e-3, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-3, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-3, f"Z height: expected {H}, got {bb.zlen}"
    
        # Topology checks for a plain box
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Volume check
        expected_vol = L * W * H
        actual_vol = final_solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Proportion checks: long, tall, narrow
        assert bb.xlen > bb.zlen, f"Proportions: expected X>Z (longer than tall), got X={bb.xlen}, Z={bb.zlen}"
        assert bb.zlen > bb.ylen, f"Proportions: expected Z>Y (taller than wide), got Z={bb.zlen}, Y={bb.ylen}"
    
        # Stronger ratio checks (ensure it's clearly long and narrow)
        assert (bb.xlen / bb.ylen) >= 4.0, f"Long vs narrow: expected X/Y >= 4, got {bb.xlen / bb.ylen}"
        assert (bb.zlen / bb.ylen) >= 2.0, f"Tall vs narrow: expected Z/Y >= 2, got {bb.zlen / bb.ylen}"
    
        # Centering check (since centered=True)
        c = final_solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00007258/gpt_generated.stl')
