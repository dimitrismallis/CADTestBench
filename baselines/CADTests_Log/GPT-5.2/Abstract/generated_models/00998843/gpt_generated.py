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
        # Parameters (mm)
        L = 80.0         # overall length in X of both tiers
        W1 = 40.0        # base width in Y
        W2 = 20.0        # upper width in Y (smaller)
        H = 15.0         # height of each tier
        hole_d = 12.0    # through-hole diameter
    
        # Upper block sits on one end of base: from x = +L/2 - L2 to +L/2
        # Here L2 equals L (same length), but we still "place at one end" by shifting it.
        # With same length, shifting doesn't change footprint; to preserve the "end placement"
        # intent, we interpret "same length" as same X-length L, but still explicitly place it
        # using a center shift of +0 (since it spans full length). If you want a visible end
        # offset, set L2 < L. We'll keep L2=L per prompt.
        L2 = L
    
        TOL = 1e-2
    
        # --- Step 1: Base rectangle sketch and extrude ---
        result = cq.Workplane("XY").rect(L, W1).extrude(H)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W1 * H
        print(f"[Step 1 - Base] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({L:.2f},{W1:.2f},{H:.2f})")
        print(f"[Step 1 - Base] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb.xlen-L)<TOL and abs(bb.ylen-W1)<TOL and abs(bb.zlen-H)<TOL) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Upper rectangle sketch on top face, extrude same height (tier) ---
        # Place smaller-width rectangle; same length L2. Centered in Y, placed at one X end.
        # If L2 == L, x_shift becomes 0, but the code keeps the "one end placement" structure.
        x_shift = (L/2 - L2/2)  # shift so it touches the +X end
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_shift, 0)
            .rect(L2, W2)
            .extrude(H)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = (L * W1 * H) + (L2 * W2 * H)
        print(f"[Step 2 - Upper tier] x_shift={x_shift:.2f} (0 means spans full length)")
        print(f"[Step 2 - Upper tier] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({L:.2f},{W1:.2f},{2*H:.2f})")
        print(f"[Step 2 - Upper tier] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 2 - Upper tier] Faces={result.faces().size()} (>=10 typical after union)")
        print(f"[Step 2 - Upper tier] {'PASS' if (abs(bb.xlen-L)<TOL and abs(bb.ylen-W1)<TOL and abs(bb.zlen-2*H)<TOL) else 'MISMATCH: tier BB'}")
    
        # --- Step 3: Through-hole at center of upper rectangular block ---
        # Center of upper block in its own local sketch coordinates:
        # (x_shift, 0) on the top face workplane used for the upper tier.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_shift, 0)
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        # Expected hole volume: cylinder through total height 2H
        hole_vol = math.pi * (hole_d/2)**2 * (2*H)
        expected_vol = (L * W1 * H) + (L2 * W2 * H) - hole_vol
        print(f"[Step 3 - Hole] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected unchanged=({L:.2f},{W1:.2f},{2*H:.2f})")
        print(f"[Step 3 - Hole] Volume={vol:.2f} expected~={expected_vol:.2f}")
        print(f"[Step 3 - Hole] Cylindrical faces={cyl_faces} (expected >=1)")
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces>=1 else 'MISMATCH: no cylindrical face (hole missing?)'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        final_vol = solid.Volume()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W1) < TOL, f"Overall Y width: expected {W1}, got {bb.ylen}"
        assert abs(bb.zlen - (2*H)) < TOL, f"Overall Z height: expected {2*H}, got {bb.zlen}"
    
        # Hole existence: at least one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Hole check: expected >=1 cylindrical face, got {cyl_faces}"
    
        # Volume check (allow some tolerance due to kernel/boolean details)
        hole_vol = math.pi * (hole_d/2)**2 * (2*H)
        expected_vol = (L * W1 * H) + (L2 * W2 * H) - hole_vol
        rel_err = abs(final_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol:.2f}, got {final_vol:.2f} (rel err {rel_err:.3f})"
    
        # Hole location sanity check: point along hole axis should be inside void (not inside solid)
        # Check a point at the hole center mid-height should be outside the solid.
        hole_center = (x_shift, 0.0, H)  # mid-height of the full 2H stack
        inside = solid.isInside(hole_center, tolerance=1e-6)
        assert inside is False, f"Hole center point should be void (outside solid). isInside({hole_center}) returned {inside}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998843/gpt_generated.stl')
