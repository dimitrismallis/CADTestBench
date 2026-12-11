import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # Units are as-given in prompt (treated as mm by CadQuery, but consistent internally)
        H = 0.375
        D_OUT = 1.5
        R_OUT = D_OUT / 2.0
    
        D_CENTER = 0.1875
        R_CENTER = D_CENTER / 2.0
    
        D_SMALL = 0.1125
        R_SMALL = D_SMALL / 2.0
    
        R_BOLT = 0.24375  # offset from center for the 3 small holes
    
        # --- Step 1: Main cylinder (Ø1.5 x 0.375) ---
        result = cq.Workplane("XY").cylinder(H, R_OUT)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * (R_OUT ** 2) * H
        print("[Step 1 - Main cylinder] BoundingBox:",
              f"x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected x=y={D_OUT}, z={H})")
        print(f"[Step 1 - Main cylinder] Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"[Step 1 - Main cylinder] Faces: {result.faces().size()} (expected 3: top, bottom, side)")
        print("[Step 1 - Main cylinder]",
              "PASS" if (abs(bb.xlen - D_OUT) < TOL and abs(bb.ylen - D_OUT) < TOL and abs(bb.zlen - H) < TOL)
              else "MISMATCH: cylinder dimensions not as expected")
    
        # --- Step 2: Central through-hole (Ø0.1875) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(D_CENTER)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_center_vol = math.pi * (R_CENTER ** 2) * H
        expected_vol = math.pi * (R_OUT ** 2) * H - hole_center_vol
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Central hole] BoundingBox:",
              f"x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected unchanged x=y={D_OUT}, z={H})")
        print(f"[Step 2 - Central hole] Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"[Step 2 - Central hole] Cylindrical faces: {cyl_faces} (expected 2: outer wall + hole wall)")
        print("[Step 2 - Central hole]",
              "PASS" if (abs(bb.xlen - D_OUT) < TOL and abs(bb.ylen - D_OUT) < TOL and abs(bb.zlen - H) < TOL)
              else "MISMATCH: bounding box changed unexpectedly after central hole")
    
        # --- Step 3: Three small through-holes (Ø0.1125) at radius 0.24375, 120° apart ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([
                (R_BOLT, 0.0),
                (R_BOLT * math.cos(math.radians(120.0)), R_BOLT * math.sin(math.radians(120.0))),
                (R_BOLT * math.cos(math.radians(240.0)), R_BOLT * math.sin(math.radians(240.0))),
            ])
            .hole(D_SMALL)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_small_vol_total = 3.0 * math.pi * (R_SMALL ** 2) * H
        expected_vol = math.pi * (R_OUT ** 2) * H - hole_center_vol - hole_small_vol_total
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 3 - 3x small holes] BoundingBox:",
              f"x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected unchanged x=y={D_OUT}, z={H})")
        print(f"[Step 3 - 3x small holes] Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"[Step 3 - 3x small holes] Cylindrical faces: {cyl_faces} (expected 5: outer + 4 hole walls)")
        print("[Step 3 - 3x small holes]",
              "PASS" if (abs(bb.xlen - D_OUT) < TOL and abs(bb.ylen - D_OUT) < TOL and abs(bb.zlen - H) < TOL)
              else "MISMATCH: bounding box changed unexpectedly after small holes")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - D_OUT) < TOL, f"Overall X length: expected {D_OUT}, got {bb.xlen}"
        assert abs(bb.ylen - D_OUT) < TOL, f"Overall Y length: expected {D_OUT}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Centering (should be centered around origin for the base cylinder)
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY: expected near (0,0), got ({c.x},{c.y})"
    
        # Cylindrical face count: 1 outer + 1 center hole + 3 small holes = 5
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5 (outer + 4 holes), got {cyl_faces}"
    
        # Volume check (analytical, within a small relative tolerance)
        expected_vol = math.pi * (R_OUT ** 2) * H - (math.pi * (R_CENTER ** 2) * H) - (3.0 * math.pi * (R_SMALL ** 2) * H)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel_err={rel_err})"
    
        # Quick sanity: should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997300/gpt_generated.stl')
