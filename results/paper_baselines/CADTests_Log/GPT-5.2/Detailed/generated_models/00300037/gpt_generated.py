import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units as given in prompt
        L = 0.75
        W = 0.199115
        H = 0.165929
    
        pad_x = 0.126106
        pad_y = 0.225664
    
        # U-shape wall thickness (not specified in prompt; pick a reasonable value)
        wall = 0.04
        overlap = 0.01
    
        # Derived inner cutout for U opening (open at the top)
        inner_w = L - 2 * wall
        inner_h = W - wall
        inner_center_y = (W / 2.0) - (inner_h / 2.0)
    
        # -------------------------
        # Step 1: U-shaped sketch (outer rect minus inner rect) + extrude
        # -------------------------
        u_sk = (
            cq.Sketch()
            .rect(L, W)  # outer
            .rect(inner_w, inner_h, mode="s").moved(cq.Location(cq.Vector(0, inner_center_y, 0)))  # inner subtract
        )
    
        result = cq.Workplane("XY").placeSketch(u_sk).extrude(H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        print("[Step 1 - U solid] BoundingBox:",
              f"xlen={bb1.xlen:.6f} (exp {L:.6f})",
              f"ylen={bb1.ylen:.6f} (exp {W:.6f})",
              f"zlen={bb1.zlen:.6f} (exp {H:.6f})")
        print(f"[Step 1 - U solid] Volume={vol1:.9f} (expected ~ (outer-inner)*H)")
        print(f"[Step 1 - U solid] Solids={result.solids().size()} Faces={result.faces().size()} Edges={result.edges().size()}")
        pass_dim_1 = (abs(bb1.xlen - L) < 1e-6) and (abs(bb1.ylen - W) < 1e-6) and (abs(bb1.zlen - H) < 1e-6)
        print(f"[Step 1 - U solid] {'PASS' if pass_dim_1 else 'MISMATCH: overall dims not as expected'}")
    
        # -------------------------
        # Step 2: Left bottom pad + extrude + union
        # -------------------------
        left_cx = (-L / 2.0) + (pad_x / 2.0) - overlap
        left_cy = (-W / 2.0) + (pad_y / 2.0) - overlap
    
        left_pad = cq.Workplane("XY").center(left_cx, left_cy).rect(pad_x, pad_y).extrude(H)
        result = result.union(left_pad)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        print("[Step 2 - Left pad union] BoundingBox:",
              f"xlen={bb2.xlen:.6f} (>= {L:.6f})",
              f"ylen={bb2.ylen:.6f} (>= {W:.6f})",
              f"zlen={bb2.zlen:.6f} (exp {H:.6f})")
        print(f"[Step 2 - Left pad union] Volume={vol2:.9f} (delta={vol2 - vol1:.9f})")
        print(f"[Step 2 - Left pad union] Solids={result.solids().size()} Faces={result.faces().size()}")
        pass_z_2 = abs(bb2.zlen - H) < 1e-6
        print(f"[Step 2 - Left pad union] {'PASS' if pass_z_2 else 'MISMATCH: height changed unexpectedly'}")
    
        # -------------------------
        # Step 3: Right bottom pad + extrude + union
        # -------------------------
        right_cx = (L / 2.0) - (pad_x / 2.0) + overlap
        right_cy = (-W / 2.0) + (pad_y / 2.0) - overlap
    
        right_pad = cq.Workplane("XY").center(right_cx, right_cy).rect(pad_x, pad_y).extrude(H)
        result = result.union(right_pad)
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        print("[Step 3 - Right pad union] BoundingBox:",
              f"xlen={bb3.xlen:.6f} (>= {L:.6f})",
              f"ylen={bb3.ylen:.6f} (>= {W:.6f})",
              f"zlen={bb3.zlen:.6f} (exp {H:.6f})")
        print(f"[Step 3 - Right pad union] Volume={vol3:.9f} (delta={vol3 - vol2:.9f})")
        print(f"[Step 3 - Right pad union] Solids={result.solids().size()} Faces={result.faces().size()} Edges={result.edges().size()}")
        pass_z_3 = abs(bb3.zlen - H) < 1e-6
        print(f"[Step 3 - Right pad union] {'PASS' if pass_z_3 else 'MISMATCH: height changed unexpectedly'}")
    
        # -------------------------
        # Final object verification
        # -------------------------
        TOL = 1e-6
        final = result.val()
        bb = final.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # At minimum, must cover original outer rectangle
        assert bb.xlen >= L - TOL, f"X length: expected at least {L}, got {bb.xlen}"
        assert bb.ylen >= W - TOL, f"Y width: expected at least {W}, got {bb.ylen}"
    
        # Pad_y > W, so Y should increase beyond W (unless completely overlapping, which it isn't by construction)
        assert bb.ylen > W, f"Y width: expected > {W} due to pads, got {bb.ylen}"
    
        # Ensure pads exist (point-inside checks)
        z_mid = H / 2.0
        assert final.isInside((left_cx, left_cy, z_mid), tolerance=1e-7), (
            f"Left pad center point not inside solid at ({left_cx},{left_cy},{z_mid})"
        )
        assert final.isInside((right_cx, right_cy, z_mid), tolerance=1e-7), (
            f"Right pad center point not inside solid at ({right_cx},{right_cy},{z_mid})"
        )
    
        # Volume sanity (bounds)
        pad_vol = pad_x * pad_y * H
        lower_bound = vol1 + 2 * pad_vol * 0.4  # allow significant overlap, but not total
        upper_bound = vol1 + 2 * pad_vol + 1e-6
        assert vol3 > lower_bound, f"Volume too small: expected > {lower_bound}, got {vol3}"
        assert vol3 <= upper_bound, f"Volume too large: expected <= {upper_bound}, got {vol3}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00300037/gpt_generated.stl')
