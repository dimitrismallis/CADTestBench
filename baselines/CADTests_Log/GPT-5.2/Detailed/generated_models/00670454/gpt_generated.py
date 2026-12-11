import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units are assumed to be mm-equivalents, but we keep them as given "units".
        L = 1.125        # length (X)
        W = 1.5          # width  (Y)
        T = 0.039474     # height (Z)
    
        hole_d = 0.059211
        hole_r = hole_d / 2.0
    
        inset_L = 0.108553   # inset from left edge along length (X)
        inset_W = 0.098684   # inset from top/bottom edges along width (Y)
    
        TOL = 1e-4
    
        # --- Step 1: Base "page" as an extruded rectangle ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Base extrude] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}  Expected: {L:.6f}, {W:.6f}, {T:.6f}")
        print(f"[Step 1 - Base extrude] Volume: {s1.Volume():.9f}  Expected: {(L*W*T):.9f}")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()}  Expected: 6")
        print("[Step 1 - Base extrude] "
              f"{'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Add two hole-punch holes near the left edge (through all) ---
        # Coordinates on top-face workplane:
        # left edge x = -L/2, bottom y = -W/2, top y = +W/2
        x_hole = -L/2.0 + inset_L
        y_top = +W/2.0 - inset_W
        y_bot = -W/2.0 + inset_W
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_hole, y_top), (x_hole, y_bot)])
            .hole(hole_d)  # default depth=None => through hole (through the solid)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        expected_vol2 = L * W * T - 2.0 * (math.pi * (hole_r ** 2) * T)
        print("[Step 2 - Holes] BoundingBox (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}  Expected unchanged: {L:.6f}, {W:.6f}, {T:.6f}")
        print(f"[Step 2 - Holes] Volume: {s2.Volume():.9f}  Expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces}  Expected: 2")
        print(f"[Step 2 - Holes] Total faces: {result.faces().size()} (should increase vs base due to hole walls)")
        print("[Step 2 - Holes] "
              f"{'PASS' if (abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-T)<TOL and cyl_faces==2) else 'MISMATCH: bbox or hole faces'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Hole presence: expect exactly 2 cylindrical faces (each thru-hole contributes one cylinder wall face)
        cyl = result.faces("%Cylinder").size()
        assert cyl == 2, f"Cylindrical faces: expected 2 (two thru-holes), got {cyl}"
    
        # Volume check (two cylindrical holes thru full thickness)
        expected_vol = L * W * T - 2.0 * (math.pi * (hole_r ** 2) * T)
        actual_vol = solid.Volume()
        # Tight tolerance since geometry is simple
        rel_err = abs(actual_vol - expected_vol) / (L * W * T)
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel_err vs base={rel_err})"
    
        # Spot-check that the hole centerlines are actually voids using isInside:
        # Use a point at mid-thickness along the hole centers (should be outside solid due to hole).
        z_mid = 0.0  # since extrude is from z=0 to z=T by default? Actually rect().extrude(T) extrudes +Z from XY plane (z=0)
        # But the solid spans z=[0,T], so use z=T/2.
        z_mid = T / 2.0
    
        # These points should be in the void => not inside the solid
        assert not solid.isInside((x_hole, y_top, z_mid), tolerance=1e-6), \
            "Top hole center point unexpectedly inside solid (hole missing/misplaced)"
        assert not solid.isInside((x_hole, y_bot, z_mid), tolerance=1e-6), \
            "Bottom hole center point unexpectedly inside solid (hole missing/misplaced)"
    
        # And a point well away from holes should be inside solid
        assert solid.isInside((0.0, 0.0, z_mid), tolerance=1e-6), \
            "Center point unexpectedly not inside solid (solid corrupted)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670454/gpt_generated.stl')
