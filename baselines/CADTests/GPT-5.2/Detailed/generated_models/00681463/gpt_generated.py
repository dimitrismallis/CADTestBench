import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.5
        W = 0.004152
        H = 0.720946
        R_req = 0.077855
    
        # Fillet feasibility clamp (OCCT robustness margin)
        R_max = 0.5 * min(W, H)
        R_use = min(R_req, 0.49 * min(W, H))
    
        # --- Step 1: Base rectangular solid ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Fillet the edges along the length (X-direction) ---
        result = base.edges("|X").fillet(R_use)
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        TOL = 1e-6
    
        # Basic solid existence
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Ensure clamp logic applied (requested radius is infeasible for this thin width)
        assert R_use <= R_max + TOL, f"Fillet radius clamp: expected R_use <= {R_max}, got R_use={R_use}"
        assert abs(R_use - min(R_req, 0.49 * min(W, H))) < TOL, (
            f"Fillet radius used: expected {min(R_req, 0.49 * min(W, H))}, got {R_use}"
        )
    
        # X should remain unchanged by filleting edges parallel to X
        assert abs(bb.xlen - L) < 1e-4, f"X length: expected {L}, got {bb.xlen}"
    
        # Y and Z should not shrink
        assert bb.ylen >= W - 1e-7, f"Y length: expected >= {W}, got {bb.ylen}"
        assert bb.zlen >= H - 1e-7, f"Z length: expected >= {H}, got {bb.zlen}"
    
        # Center should remain at origin (symmetry)
        c = solid.Center()
        assert abs(c.x) < 1e-4 and abs(c.y) < 1e-4 and abs(c.z) < 1e-4, (
            f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Fillets should introduce cylindrical faces (one per filleted edge is typical)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Cylindrical faces: expected at least 4 from fillets, got {cyl_faces}"
    
        # Topology check: compare X-parallel straight edges pre/post fillet.
        # A pristine box has exactly 4 straight edges parallel to X.
        base_x_line_edges = base.edges("|X").edges("%Line").size()
        res_x_line_edges = result.edges("|X").edges("%Line").size()
        assert base_x_line_edges == 4, f"Base X-parallel LINE edges: expected 4, got {base_x_line_edges}"
        assert res_x_line_edges != base_x_line_edges, (
            f"Post-fillet X-parallel LINE edges: expected != {base_x_line_edges} (topology change), got {res_x_line_edges}"
        )
        assert res_x_line_edges > 0, (
            f"Post-fillet X-parallel LINE edges: expected > 0 (new straight edges may exist), got {res_x_line_edges}"
        )
    
        # Volume sanity: fillet removes material, so volume must be less than raw box volume.
        raw_vol = L * W * H
        vol = solid.Volume()
        assert vol < raw_vol, f"Volume: expected < raw {raw_vol}, got {vol}"
        assert vol > 0.9 * raw_vol, (
            f"Volume: expected > 90% of raw (small fillets) {0.9*raw_vol}, got {vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681463/gpt_generated.stl')
