import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        s = 0.929516
        d = (2.0 / 3.0) * s  # ~0.619677333...
        r = d / 2.0
        h = 0.3
        tri_h = (math.sqrt(3) / 2.0) * s  # equilateral height
    
        # Triangle vertices (centroid at origin; apex downwards)
        v1 = (-s / 2.0, tri_h / 3.0)
        v2 = ( s / 2.0, tri_h / 3.0)
        v3 = (0.0, -2.0 * tri_h / 3.0)  # bottom apex (down)
    
        tri_area = (math.sqrt(3) / 4.0) * s * s
        exp_vol_tri = tri_area * h
    
        # --- Step 1: Create triangle prism by extruding triangle wire ---
        tri_prism = (
            cq.Workplane("XY")
            .moveTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .close()
            .extrude(h)
        )
    
        # --- Debug: Step 1 ---
        bb1 = tri_prism.val().BoundingBox()
        vol1 = tri_prism.val().Volume()
        print(f"[Step 1 - Triangle prism] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f} (expected zlen={h:.6f})")
        print(f"[Step 1 - Triangle prism] Expected xlen ~{s:.6f}, ylen ~{tri_h:.6f}")
        print(f"[Step 1 - Triangle prism] Volume={vol1:.9f} (expected ~{exp_vol_tri:.9f})")
        print(f"[Step 1 - Triangle prism] Solids={tri_prism.solids().size()} (expected: 1)")
        print(f"[Step 1 - Triangle prism] Faces={tri_prism.faces().size()} (expected: 5)")
        pass1 = (
            abs(bb1.xlen - s) < 2e-3 and
            abs(bb1.ylen - tri_h) < 2e-3 and
            abs(bb1.zlen - h) < 1e-6 and
            abs(vol1 - exp_vol_tri) / exp_vol_tri < 1e-3
        )
        print(f"[Step 1 - Triangle prism] {'PASS' if pass1 else 'MISMATCH: triangle prism unexpected'}")
    
        # --- Step 2: Create half-cylinder cutter (extruded semicircle) and cut it out ---
        cx, cy = v3
        left = (cx - r, cy)
        right = (cx + r, cy)
    
        cutter = (
            cq.Workplane("XY")
            .moveTo(left[0], left[1])
            .threePointArc((cx, cy + r), right)  # arc bulges upward
            .lineTo(left[0], left[1])
            .close()
            .extrude(h)
        )
    
        result = tri_prism.cut(cutter)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Semicircle cut] BB xmin={bb2.xmin:.6f}, xmax={bb2.xmax:.6f}, ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Semicircle cut] BB xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Semicircle cut] Volume={vol2:.9f} (should be < {vol1:.9f})")
        print(f"[Step 2 - Semicircle cut] Cylindrical faces=%Cylinder count={cyl_faces2} (expected: >=1)")
        print(f"[Step 2 - Semicircle cut] Solids={result.solids().size()} (expected: 1)")
        pass2 = (vol2 < vol1) and (cyl_faces2 >= 1) and (result.solids().size() == 1)
        print(f"[Step 2 - Semicircle cut] {'PASS' if pass2 else 'MISMATCH: cut may have failed'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # X and Z extents should remain unchanged (cut does not extend outward)
        assert abs(bb.xlen - s) < 2e-3, f"X size: expected ~{s}, got {bb.xlen}"
        assert abs(bb.zlen - h) < 1e-6, f"Z size: expected {h}, got {bb.zlen}"
    
        # Y extents: top should remain at original triangle top (y = tri_h/3)
        expected_ymax = tri_h / 3.0
        assert abs(bb.ymax - expected_ymax) < 2e-3, f"Y max: expected ~{expected_ymax}, got {bb.ymax}"
    
        # Bottom should be raised (ymin > original apex y), and overall ylen reduced
        original_ymin = -2.0 * tri_h / 3.0
        assert bb.ymin > original_ymin + 1e-6, f"Y min: expected > {original_ymin} after cut, got {bb.ymin}"
        assert bb.ylen < tri_h - 1e-6, f"Y len: expected < {tri_h} after cut, got {bb.ylen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume: (triangle prism minus half-cylinder) is NOT correct because cut only overlaps part of triangle.
        # Use a weaker but meaningful bound: volume should be between (tri_vol - semi_vol) and tri_vol.
        semi_vol = (0.5 * math.pi * r * r) * h
        assert vol2 < exp_vol_tri, f"Volume: expected less than triangle volume {exp_vol_tri}, got {vol2}"
        assert vol2 > exp_vol_tri - semi_vol - 1e-6, (
            f"Volume lower bound: expected > tri_vol - semi_vol = {exp_vol_tri - semi_vol}, got {vol2}"
        )
    
        # Feature check: semicircle arc extrusion should create cylindrical face(s)
        assert result.faces("%Cylinder").size() >= 1, (
            f"Cylindrical faces: expected >=1 from semicircle cut, got {result.faces('%Cylinder').size()}"
        )
    
        # One top and one bottom face at z extrema
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998714/gpt_generated.stl')
