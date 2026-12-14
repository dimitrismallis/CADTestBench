import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt)
        h = 0.75
        od = 0.85714
        id_ = 0.535714
        ro = od / 2.0
        ri = id_ / 2.0
        TOL = 1e-3
    
        # --- Step 1: Outer cylinder ---
        # Use a circle on XY and extrude upward so the bottom is at Z=0 and top at Z=h
        result = cq.Workplane("XY").circle(ro).extrude(h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = math.pi * (ro ** 2) * h
        print("[Step 1 - Outer cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected=({od:.6f}, {od:.6f}, {h:.6f})")
        print(f"  zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} expected=(0.000000, {h:.6f})")
        print(f"  Volume={vol1:.9f} expected={expected_vol1:.9f}")
        print(f"  Faces total={result.faces().size()} (typical cylinder: 3)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected=1")
        print("  " + ("PASS" if (abs(bb1.xlen-od) < TOL and abs(bb1.zlen-h) < TOL and abs(vol1-expected_vol1)/expected_vol1 < 1e-3) else "MISMATCH"))
    
        # --- Step 2: Cut inner through-hole ---
        # Make hole from the top face through all (guarantees concentric and full depth)
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(id_)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = math.pi * (ro ** 2 - ri ** 2) * h
        print("[Step 2 - Inner through-hole]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected=({od:.6f}, {od:.6f}, {h:.6f})")
        print(f"  Volume={vol2:.9f} expected={expected_vol2:.9f}")
        print(f"  Faces total={result.faces().size()} (tube typical: 4)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected=2 (OD+ID)")
        print("  " + ("PASS" if (abs(bb2.xlen-od) < TOL and abs(bb2.zlen-h) < TOL and abs(vol2-expected_vol2)/expected_vol2 < 1e-3) else "MISMATCH"))
    
        # --- Final object verification ---
        final = result
        sf = final.val()
        bb = sf.BoundingBox()
        vol = sf.Volume()
    
        expected_vol = math.pi * (ro ** 2 - ri ** 2) * h
    
        # Overall extents
        assert abs(bb.xlen - od) < TOL, f"OD/X extent: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"OD/Y extent: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Height/Z extent: expected {h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Z max: expected {h}, got {bb.zmax}"
    
        # Volume check
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {vol} (rel err {rel_err})"
    
        # Face-type sanity checks
        cyl_faces = final.faces("%Cylinder").size()
        plane_faces = final.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces (top+bottom annuli): expected 2, got {plane_faces}"
    
        # Center of mass should lie on axis; X,Y near 0
        com = cq.Shape.centerOfMass(sf)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"COM (x,y) expected near (0,0), got ({com.x},{com.y})"
        assert abs(com.z - h/2.0) < TOL, f"COM z expected {h/2.0}, got {com.z}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00004495/gpt_generated.stl')
