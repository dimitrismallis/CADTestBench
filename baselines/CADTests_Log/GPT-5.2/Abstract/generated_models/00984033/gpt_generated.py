import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(wp: cq.Workplane):
        s = wp.val()
        bb = s.BoundingBox()
        return bb, s.Volume(), wp.faces().size(), wp.edges().size(), wp.vertices().size()
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 120.0   # plate length (X)
        W = 60.0    # plate width  (Y)
        T = 6.0     # plate thickness (Z)
    
        hole_d = 8.0
        hole_r = hole_d / 2.0
    
        # Hole placement: near top-left corner on the top face, along the length (X)
        margin_x = 15.0
        margin_y = 12.0
        pitch_x = 18.0
        hole_pts = [
            (-L / 2 + margin_x + i * pitch_x, +W / 2 - margin_y)
            for i in range(3)
        ]
    
        # --- Step 1: Create rectangular plate (sketch rectangle, extrude thickness) ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        bb, vol, fcnt, ecnt, vcnt = _bb_info(result)
        expected_vol_1 = L * W * T
        print(f"[Step 1 - Plate] BoundingBox (xlen,ylen,zlen)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({L:.2f},{W:.2f},{T:.2f})")
        print(f"[Step 1 - Plate] Volume={vol:.2f} expected={expected_vol_1:.2f}")
        print(f"[Step 1 - Plate] Faces={fcnt} (expected 6 for a box-like extrusion)")
        print(f"[Step 1 - Plate] Edges={ecnt}, Vertices={vcnt}")
        print(f"[Step 1 - Plate] {'PASS' if (abs(bb.xlen-L)<1e-6 and abs(bb.ylen-W)<1e-6 and abs(bb.zlen-T)<1e-6) else 'MISMATCH: plate dimensions'}")
    
        # --- Step 2: Cut three circular through-holes from the top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2, vol2, fcnt2, ecnt2, vcnt2 = _bb_info(result)
        cyl_faces = result.faces("%Cylinder").size()
        expected_hole_vol = 3 * math.pi * (hole_r ** 2) * T
        expected_vol_2 = expected_vol_1 - expected_hole_vol
        print(f"[Step 2 - Holes] BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected unchanged=({L:.2f},{W:.2f},{T:.2f})")
        print(f"[Step 2 - Holes] Volume={vol2:.2f} expected~={expected_vol_2:.2f} (plate - 3 thru-holes)")
        print(f"[Step 2 - Holes] Cylindrical faces={cyl_faces} (expected 3)")
        print(f"[Step 2 - Holes] Faces={fcnt2}, Edges={ecnt2}, Vertices={vcnt2}")
        print(f"[Step 2 - Holes] {'PASS' if (cyl_faces==3 and abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-T)<1e-6) else 'MISMATCH: hole cut or overall dims'}")
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole verification: exactly 3 cylindrical faces for 3 thru-holes
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (3 holes), got {cyl_faces}"
    
        # Placement/through-hole verification using isInside:
        # - A point at the hole center at mid-thickness should NOT be inside the solid.
        # - A point offset radially beyond the hole should be inside the solid.
        z_mid = (bb.zmin + bb.zmax) / 2.0
        for i, (x, y) in enumerate(hole_pts):
            center_pt = (x, y, z_mid)
            outside_pt = (x + hole_r + 2.0, y, z_mid)
    
            assert not solid.isInside(center_pt), (
                f"Hole {i} center void: expected point {center_pt} NOT inside solid (should be in hole), but it was inside"
            )
            assert solid.isInside(outside_pt), (
                f"Material near hole {i}: expected point {outside_pt} inside solid, but it was not"
            )
    
            # Additional "near top-left" sanity checks
            assert x < 0, f"Hole {i} X position: expected near left side (negative x), got {x}"
            assert y > 0, f"Hole {i} Y position: expected near top side (positive y), got {y}"
            assert x > (-L / 2 + hole_r), f"Hole {i} X position: expected hole fully inside plate, got x={x}"
            assert y < (W / 2 - hole_r), f"Hole {i} Y position: expected hole fully inside plate, got y={y}"
    
        # Verify holes arranged along length with equal pitch and same Y (symmetric/aligned)
        ys = [p[1] for p in hole_pts]
        assert max(ys) - min(ys) < TOL, f"Hole Y alignment: expected all same Y, got {ys}"
        xs = [p[0] for p in hole_pts]
        dx1 = xs[1] - xs[0]
        dx2 = xs[2] - xs[1]
        assert abs(dx1 - pitch_x) < TOL and abs(dx2 - pitch_x) < TOL, (
            f"Hole X pitch: expected {pitch_x}, got dx1={dx1}, dx2={dx2}"
        )
    
        # Volume verification (within a small tolerance)
        expected_vol = (L * W * T) - (3 * math.pi * (hole_r ** 2) * T)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00984033/gpt_generated.stl')
