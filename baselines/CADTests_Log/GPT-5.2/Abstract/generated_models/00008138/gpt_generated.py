import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (interpreting "very long" and "medium sized inner radius")
        outer_radius = 20.0
        inner_radius = 10.0  # medium relative to outer radius
        length = 300.0       # very long relative to radius
    
        TOL = 1e-3
    
        # --- Step 1: Outer solid cylinder ---
        result = cq.Workplane("XY").cylinder(length, outer_radius)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * outer_radius**2 * length
        print("[Step 1 - Outer cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) "
              f"expected (~{2*outer_radius:.3f},~{2*outer_radius:.3f},~{length:.3f})")
        print(f"  Volume={s1.Volume():.3f} expected={expected_vol1:.3f}")
        print(f"  Faces={result.faces().size()} (expected 3: 2 planar + 1 cylindrical)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} (expected 1)")
        ok1 = (
            abs(bb1.xlen - 2*outer_radius) < 1e-2 and
            abs(bb1.ylen - 2*outer_radius) < 1e-2 and
            abs(bb1.zlen - length) < 1e-2 and
            abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-3
        )
        print(f"  {'PASS' if ok1 else 'MISMATCH: outer cylinder geometry unexpected'}")
    
        # --- Step 2: Cut inner cylinder to make it hollow (through all) ---
        # Cut from the top face with a workplane centered on the cylinder axis.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(inner_radius * 2)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = math.pi * (outer_radius**2 - inner_radius**2) * length
        print("[Step 2 - Hollowing cut]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.3f},{bb2.ylen:.3f},{bb2.zlen:.3f}) "
              f"expected (~{2*outer_radius:.3f},~{2*outer_radius:.3f},~{length:.3f})")
        print(f"  Volume={s2.Volume():.3f} expected={expected_vol2:.3f}")
        print(f"  Faces={result.faces().size()} (expected 4: 2 planar annuli + 2 cylindrical walls)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} (expected 2: outer+inner)")
        ok2 = (
            abs(bb2.xlen - 2*outer_radius) < 1e-2 and
            abs(bb2.ylen - 2*outer_radius) < 1e-2 and
            abs(bb2.zlen - length) < 1e-2 and
            abs(s2.Volume() - expected_vol2) / expected_vol2 < 2e-3
        )
        print(f"  {'PASS' if ok2 else 'MISMATCH: hollow cylinder geometry unexpected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - 2 * outer_radius) < 1e-2, f"X size: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < 1e-2, f"Y size: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - length) < 1e-2, f"Z size: expected {length}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face type checks (tube should have inner + outer cylindrical faces)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Planar faces: two annular end faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 end faces, got {plane_faces}"
    
        # Volume check
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * length
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 2e-3, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Basic centering: should be centered about origin in X/Y and symmetric in Z
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Confirm there is a through-hole along Z by checking a point on axis is not inside
        # (axis should be hollow)
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), "Expected axis point (0,0,0) to be hollow (not inside solid)"
    
        # Confirm material exists between inner and outer radius at mid-length
        assert solid.isInside(((inner_radius + outer_radius) / 2.0, 0, 0), tolerance=1e-6), (
            "Expected point within wall thickness to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00008138/gpt_generated.stl')
