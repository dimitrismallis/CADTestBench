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
        # Units are as given in prompt (treated as "mm-equivalent" in CadQuery units)
    
        # --- Parameters ---
        top_L = 1.20302
        top_W = 0.55872
        top_H = 0.020134
    
        leg_S = 0.060403  # square side length and width
        leg_H = 0.75
    
        TOL = 1e-6
    
        # Derived placement:
        # Tabletop is centered at origin: z spans [-top_H/2, +top_H/2]
        # Legs should be linked to bottom face: leg top at z = -top_H/2
        # Create legs centered at their own mid-height then translate so top meets tabletop bottom.
        leg_center_z = -top_H / 2 - leg_H / 2
    
        # Corner XY positions: keep legs fully under the top, flush to the corners.
        x_corner = top_L / 2 - leg_S / 2
        y_corner = top_W / 2 - leg_S / 2
        leg_pts = [
            ( x_corner,  y_corner),
            ( x_corner, -y_corner),
            (-x_corner,  y_corner),
            (-x_corner, -y_corner),
        ]
    
        # --- Step 1: Table top ---
        result = cq.Workplane("XY").box(top_L, top_W, top_H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = top_L * top_W * top_H
        print(f"[Step 1 - Top] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({top_L:.6f},{top_W:.6f},{top_H:.6f})")
        print(f"[Step 1 - Top] Volume={vol:.9f} expected={expected_vol:.9f}")
        print(f"[Step 1 - Top] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Top] PASS={abs(bb.xlen-top_L)<1e-9 and abs(bb.ylen-top_W)<1e-9 and abs(bb.zlen-top_H)<1e-9}")
    
        # --- Step 2: Legs (4x) unioned to top ---
        # Create a single leg centered at origin, then place at four corners with translations.
        leg = cq.Workplane("XY").box(leg_S, leg_S, leg_H, centered=True)
        legs = cq.Workplane("XY")
        for (lx, ly) in leg_pts:
            legs = legs.union(leg.translate((lx, ly, leg_center_z)))
    
        result = result.union(legs)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Expected final bounding box:
        expected_x = top_L
        expected_y = top_W
        expected_z = top_H + leg_H  # top thickness plus leg height downward
        expected_vol = (top_L * top_W * top_H) + 4.0 * (leg_S * leg_S * leg_H)
    
        print(f"[Step 2 - Add legs] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({expected_x:.6f},{expected_y:.6f},{expected_z:.6f})")
        print(f"[Step 2 - Add legs] BB zmin={bb.zmin:.6f} zmax={bb.zmax:.6f} expected zmin={(-top_H/2 - leg_H):.6f} zmax={(top_H/2):.6f}")
        print(f"[Step 2 - Add legs] Volume={vol:.9f} expected={expected_vol:.9f}")
        print(f"[Step 2 - Add legs] Solids={result.solids().size()} expected=1 (after union)")
        print(f"[Step 2 - Add legs] Faces(total)={result.faces().size()} (informational)")
        print(f"[Step 2 - Add legs] PASS={abs(bb.xlen-expected_x)<1e-9 and abs(bb.ylen-expected_y)<1e-9 and abs(bb.zlen-expected_z)<1e-9}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - top_L) < 1e-6, f"Overall X length: expected {top_L}, got {bb.xlen}"
        assert abs(bb.ylen - top_W) < 1e-6, f"Overall Y width: expected {top_W}, got {bb.ylen}"
        assert abs(bb.zmax - (top_H/2)) < 1e-6, f"Overall zmax: expected {top_H/2}, got {bb.zmax}"
        assert abs(bb.zmin - (-top_H/2 - leg_H)) < 1e-6, f"Overall zmin: expected {-top_H/2 - leg_H}, got {bb.zmin}"
        assert abs(bb.zlen - (top_H + leg_H)) < 1e-6, f"Overall Z height: expected {top_H + leg_H}, got {bb.zlen}"
    
        # Single solid after unions
        assert result.solids().size() == 1, f"Expected 1 solid after union, got {result.solids().size()}"
    
        # Volume check (simple union, no overlap volume expected beyond shared face contact)
        expected_vol = (top_L * top_W * top_H) + 4.0 * (leg_S * leg_S * leg_H)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-6, f"Volume mismatch: expected {expected_vol}, got {actual_vol}, rel_err={rel_err}"
    
        # Check that there is exactly one top face at zmax and it is planar
        assert result.faces(">Z").size() == 1, f"Expected 1 face at >Z (table top), got {result.faces('>Z').size()}"
        assert result.faces(">Z").faces("%Plane").size() == 1, "Top face should be planar"
    
        # Verify legs exist at the 4 corner locations by probing inside each leg near its center
        # Pick a point at each leg center (x,y, leg_center_z) and ensure it's inside the final solid.
        for (lx, ly) in leg_pts:
            pt = (lx, ly, leg_center_z)
            inside = solid.isInside(pt, tolerance=1e-9)
            assert inside, f"Expected point {pt} to be inside a leg/solid, but it is not."
    
        # Verify there is empty space outside legs but under tabletop near corners (just outside leg footprint)
        # Sample points slightly beyond the leg square but still under the top area.
        eps = leg_S * 0.1
        probe_z = -top_H/2 - leg_H/2
        outside_pts = [
            ( x_corner + leg_S/2 + eps,  y_corner, probe_z),
            ( x_corner,  y_corner + leg_S/2 + eps, probe_z),
            (-x_corner - leg_S/2 - eps, -y_corner, probe_z),
            (-x_corner, -y_corner - leg_S/2 - eps, probe_z),
        ]
        for pt in outside_pts:
            # These should still be under the tabletop plan area, but outside the leg columns, hence not inside solid.
            # (They are below the tabletop bottom, so only legs occupy space there.)
            inside = solid.isInside(pt, tolerance=1e-9)
            assert not inside, f"Expected point {pt} to be outside solid (between legs), but it is inside."
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00001817/gpt_generated.stl')
