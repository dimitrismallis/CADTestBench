import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        L = 1.5
        W = 0.413793
        H = 0.031034
    
        cut_L = (L - 1.28276) / 2.0
        cut_W = (W - 0.31034)
        r = 0.025
    
        # Symmetric placement so outer edge of each cutout aligns with plate edge
        x_off = (L / 2.0) - (cut_L / 2.0)
    
        TOL_DIM = 1e-6
    
        # helper: build a cutout wire centered at (cx,cy) with fillets on the two corners on the "outer" X side
        # outer_side: "left" or "right" (relative to global X)
        def cutout_wire_on(wp: cq.Workplane, cx: float, cy: float, outer_side: str) -> cq.Workplane:
            # rectangle half-dims
            hx = cut_L / 2.0
            hy = cut_W / 2.0
    
            # corner coords (local)
            # top-left, top-right, bottom-right, bottom-left
            tl = (cx - hx, cy + hy)
            tr = (cx + hx, cy + hy)
            br = (cx + hx, cy - hy)
            bl = (cx - hx, cy - hy)
    
            # Build a profile with two rounded corners on the outer side.
            # Use a path with radiusArc to create the two quarter-circles.
            # For left outer side: round tl and bl (corners at x=cx-hx)
            # For right outer side: round tr and br (corners at x=cx+hx)
            if outer_side == "left":
                # Start near top edge, just to the right of top-left corner
                p0 = (tl[0] + r, tl[1])
                p1 = (tr[0], tr[1])
                p2 = (br[0], br[1])
                p3 = (bl[0] + r, bl[1])
                # Arc endpoints around left corners:
                # bottom-left arc: from (bl.x + r, bl.y) to (bl.x, bl.y + r)
                # top-left arc: from (tl.x, tl.y - r) to (tl.x + r, tl.y)
                return (
                    wp
                    .moveTo(*p0)
                    .lineTo(*p1)
                    .lineTo(*p2)
                    .lineTo(bl[0], bl[1])                 # go to sharp bottom-left corner
                    .radiusArc((bl[0], bl[1] + r), r)     # round bottom-left
                    .lineTo(tl[0], tl[1] - r)             # up left edge to near top-left
                    .radiusArc((tl[0] + r, tl[1]), r)     # round top-left back to start point
                    .close()
                    .wire()
                )
            elif outer_side == "right":
                # Start near top-right corner, just to the left of it
                p0 = (tr[0] - r, tr[1])
                p1 = (tl[0], tl[1])
                p2 = (bl[0], bl[1])
                p3 = (br[0] - r, br[1])
                # Round top-right and bottom-right corners
                return (
                    wp
                    .moveTo(*p0)
                    .lineTo(*p1)
                    .lineTo(*p2)
                    .lineTo(br[0], br[1])                 # sharp bottom-right
                    .radiusArc((br[0] - r, br[1]), r)     # round bottom-right to point on bottom edge
                    .lineTo(tr[0], tr[1] - r)             # up right edge to near top-right
                    .radiusArc((tr[0] - r, tr[1]), r)     # round top-right back to start
                    .close()
                    .wire()
                )
            else:
                raise ValueError("outer_side must be 'left' or 'right'")
    
        # ---------------- Step 1: Base plate ----------------
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base plate] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} (expected {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base plate] Volume: {vol1:.9f} (expected {exp_vol1:.9f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        ok1 = (abs(bb1.xlen - L) < TOL_DIM and abs(bb1.ylen - W) < TOL_DIM and abs(bb1.zlen - H) < TOL_DIM)
        print(f"[Step 1 - Base plate] {'PASS' if ok1 else 'MISMATCH: plate dimensions incorrect'}")
    
        # ---------------- Step 2: Create two cutout wires on top face ----------------
        top_wp = result.faces(">Z").workplane(centerOption="CenterOfMass")
    
        left_wp = cutout_wire_on(top_wp, cx=-x_off, cy=0.0, outer_side="left")
        right_wp = cutout_wire_on(top_wp, cx= x_off, cy=0.0, outer_side="right")
    
        left_wire = left_wp.val()
        right_wire = right_wp.val()
    
        # --- Debug: Step 2 ---
        print(f"[Step 2 - Cutout params] cut_L={cut_L:.6f}, cut_W={cut_W:.6f}, r={r:.6f}, x_off={x_off:.6f}")
        # area estimate for expected volume removal
        A_rect = cut_L * cut_W
        A_cut = A_rect - 2.0 * (r**2) * (1.0 - math.pi / 4.0)
        print(f"[Step 2 - Cutout profile] Approx single profile area: {A_cut:.9f} (rect {A_rect:.9f})")
        print(f"[Step 2 - Cutout profile] Left wires in WP: {left_wp.size()} (expected 1), Right wires in WP: {right_wp.size()} (expected 1)")
        print(f"[Step 2 - Cutout profile] PASS" if (left_wp.size() == 1 and right_wp.size() == 1) else "[Step 2 - Cutout profile] MISMATCH: wire creation failed")
    
        # ---------------- Step 3: Cut through all using the two wires ----------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .placeSketch(cq.Sketch().face(left_wire), cq.Sketch().face(right_wire))
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        exp_removed = 2.0 * A_cut * H
        exp_vol3 = exp_vol1 - exp_removed
        print("[Step 3 - Cutouts applied] BoundingBox (x,y,z): "
              f"{bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f} (expected unchanged {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 3 - Cutouts applied] Volume: {vol3:.9f} (expected ~{exp_vol3:.9f})")
        print(f"[Step 3 - Cutouts applied] Faces total: {result.faces().size()}")
        print(f"[Step 3 - Cutouts applied] Cylindrical faces: {result.faces('%Cylinder').size()}")
        ok3 = (abs(bb3.xlen - L) < TOL_DIM and abs(bb3.ylen - W) < TOL_DIM and abs(bb3.zlen - H) < TOL_DIM)
        print(f"[Step 3 - Cutouts applied] {'PASS' if ok3 else 'MISMATCH: overall dimensions changed unexpectedly'}")
    
        # ---------------- Final object verification ----------------
        final = result.val()
        bb = final.BoundingBox()
    
        # Dimensions
        assert abs(bb.xlen - L) < TOL_DIM, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL_DIM, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL_DIM, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume approximate
        vol = final.Volume()
        rel_err = abs(vol - exp_vol3) / exp_vol3
        assert rel_err < 0.05, f"Volume: expected ~{exp_vol3:.9f}, got {vol:.9f} (rel err {rel_err:.3%})"
    
        # Symmetry: cutouts are symmetric, COM should remain at origin
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z) < 1e-6, f"Center of mass Z: expected ~0, got {com.z}"
    
        # There should be curved faces from the rounded corners (likely cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Cylindrical faces: expected >=4 from 4 rounded corners total, got {cyl_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998088/gpt_generated.stl')
