import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units are treated as mm by CadQuery, but we keep "units" as given.
        H = 1.5
        OD = 0.75
        ID = 0.3125
        OR = OD / 2.0
        IR = ID / 2.0
    
        # --- Step 1: Create outer cylinder along +Z (temporary orientation) ---
        result = cq.Workplane("XY").cylinder(H, OR)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Outer cylinder (axis=Z)]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected ~({OD:.6f}, {OD:.6f}, {H:.6f})")
        print(f"  Volume={s1.Volume():.9f} expected ~{(math.pi*OR*OR*H):.9f}")
        print(f"  Faces total={result.faces().size()} expected 3 (2 planar + 1 cylindrical)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected 1")
        ok1 = (
            abs(bb1.xlen - OD) < 1e-6 and
            abs(bb1.ylen - OD) < 1e-6 and
            abs(bb1.zlen - H) < 1e-6 and
            result.faces("%Cylinder").size() == 1
        )
        print(f"  {'PASS' if ok1 else 'MISMATCH: outer cylinder geometry unexpected'}")
    
        # --- Step 2: Cut inner hole (coaxial with Z) ---
        # Use cutThruAll on top face to ensure it fully removes through the cylinder.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(IR).cutThruAll()
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = math.pi * (OR**2 - IR**2) * H
        print("[Step 2 - Inner cut (still axis=Z)]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected unchanged ~({OD:.6f}, {OD:.6f}, {H:.6f})")
        print(f"  Volume={s2.Volume():.9f} expected ~{expected_vol2:.9f}")
        print(f"  Faces total={result.faces().size()} expected 4 (2 planar annuli + 2 cylindrical)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected 2 (OD + ID)")
        ok2 = (
            abs(bb2.xlen - OD) < 1e-6 and
            abs(bb2.ylen - OD) < 1e-6 and
            abs(bb2.zlen - H) < 1e-6 and
            abs(s2.Volume() - expected_vol2) / expected_vol2 < 1e-6 and
            result.faces("%Cylinder").size() == 2
        )
        print(f"  {'PASS' if ok2 else 'MISMATCH: hollowing step unexpected'}")
    
        # --- Step 3: Rotate to horizontal orientation ---
        # Rotate about Y so original Z axis becomes X axis.
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Rotate to horizontal (axis=X)]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected ~(H, OD, OD)=({H:.6f}, {OD:.6f}, {OD:.6f})")
        print(f"  Volume={s3.Volume():.9f} expected unchanged ~{expected_vol2:.9f}")
        print(f"  Faces total={result.faces().size()} expected 4")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected 2")
        ok3 = (
            abs(bb3.xlen - H) < 1e-6 and
            abs(bb3.ylen - OD) < 1e-6 and
            abs(bb3.zlen - OD) < 1e-6 and
            abs(s3.Volume() - expected_vol2) / expected_vol2 < 1e-6
        )
        print(f"  {'PASS' if ok3 else 'MISMATCH: rotation/orientation unexpected'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size: horizontal along X
        assert abs(bb.xlen - H) < TOL, f"Overall length along X: expected {H}, got {bb.xlen}"
        assert abs(bb.ylen - OD) < TOL, f"Overall OD along Y: expected {OD}, got {bb.ylen}"
        assert abs(bb.zlen - OD) < TOL, f"Overall OD along Z: expected {OD}, got {bb.zlen}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume check: tube volume
        expected_vol = math.pi * (OR**2 - IR**2) * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face type checks: should have 2 cylindrical faces (outer+inner)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
    
        # Simple center check: centered at origin after rotation
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, (
            f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00004596/gpt_generated.stl')
