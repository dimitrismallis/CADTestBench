import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        h1 = 0.242143
        h2 = 0.321568
        h_total = 0.56371
    
        d_small = 0.332143
        d_large = 0.728571
    
        r_small = d_small / 2.0
        r_large = d_large / 2.0
    
        # Outer diameter is not specified in the prompt.
        # Choose a constant OD that is safely larger than the largest bore.
        d_outer = 1.0
        r_outer = d_outer / 2.0
    
        # --- Step 1: Create a solid cylinder (outer body) to full height ---
        result = cq.Workplane("XY").circle(r_outer).extrude(h_total)
    
        # --- Step 2: Cut the small bore through the full height ---
        result = result.faces(">Z").workplane().hole(d_small)
    
        # --- Step 3: Enlarge the bore for the upper segment only (height h2) ---
        result = result.faces(">Z").workplane().hole(d_large, depth=h2)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.zlen - h_total) < TOL, f"Overall height Z: expected {h_total}, got {bb.zlen}"
        assert abs(bb.xlen - d_outer) < TOL, f"Overall OD X: expected {d_outer}, got {bb.xlen}"
        assert abs(bb.ylen - d_outer) < TOL, f"Overall OD Y: expected {d_outer}, got {bb.ylen}"
    
        # Z extents (extrude from z=0 to z=h_total)
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - h_total) < TOL, f"Top Z: expected {h_total}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer OD + lower small bore + upper large bore
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (1 outer + 2 bores), got {cyl_faces}"
    
        # Functional checks via inside-test points:
        z_low = h1 * 0.5
        z_up = h1 + h2 * 0.5
        test_r = (r_small + r_large) * 0.5
    
        # Lower section: between small and large radius should be solid
        assert solid.isInside((test_r, 0, z_low), tolerance=1e-6), (
            f"Lower section wall existence: expected point (r={test_r}, z={z_low}) inside solid, but it was not"
        )
    
        # Upper section: between small and large radius should be void (enlarged bore)
        assert not solid.isInside((test_r, 0, z_up), tolerance=1e-6), (
            f"Upper section enlarged bore: expected point (r={test_r}, z={z_up}) outside solid (in hole), but it was inside"
        )
    
        # Small bore region: should be void throughout
        z_mid = h_total * 0.5
        assert not solid.isInside((r_small * 0.5, 0, z_mid), tolerance=1e-6), (
            "Small bore continuity: expected point inside small radius to be void, but it was inside solid"
        )
    
        # Outside OD: should be outside
        assert not solid.isInside((r_outer * 1.1, 0, z_mid), tolerance=1e-6), (
            "Outside OD: expected point outside outer radius to be outside solid, but it was inside"
        )
    
        # Volume check against analytic stepped-bore model:
        outer_vol = math.pi * (r_outer ** 2) * h_total
        small_bore_vol = math.pi * (r_small ** 2) * h_total
        extra_top_vol = math.pi * ((r_large ** 2) - (r_small ** 2)) * h2
        expected_vol = outer_vol - small_bore_vol - extra_top_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f} (rel err {rel_err:.4f})"
        )
    
        # Center of mass: should be centered in X/Y; Z is shifted due to upper larger bore.
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, (
            f"Center of mass XY: expected near (0,0), got ({com.x},{com.y})"
        )
    
        # Expected COM Z analytically:
        # Treat as (outer cylinder) - (small bore full) - (extra top annulus removed)
        V_out = outer_vol
        z_out = h_total / 2.0
    
        V_small = small_bore_vol
        z_small = h_total / 2.0
    
        V_extra = extra_top_vol
        z_extra = h1 + h2 / 2.0
    
        V_net = V_out - V_small - V_extra
        z_expected = (V_out * z_out - V_small * z_small - V_extra * z_extra) / V_net
    
        assert abs(com.z - z_expected) < 2e-3, (
            f"Center of mass Z: expected {z_expected}, got {com.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00039681/gpt_generated.stl')
