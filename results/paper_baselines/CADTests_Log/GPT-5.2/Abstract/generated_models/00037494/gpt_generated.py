import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_size = 40.0   # outer square side (X and Z)
        inner_size = 30.0   # inner square side (X and Z)
        length_y = 80.0     # length along Y
    
        TOL = 1e-3
    
        # --- Step 1: Outer square in XZ plane, extrude along +Y ---
        result = cq.Workplane("XZ").rect(outer_size, outer_size).extrude(length_y)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = outer_size * outer_size * length_y
        print("[Step 1 - Outer extrusion] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) "
              f"expected ~({outer_size:.3f}, {length_y:.3f}, {outer_size:.3f})")
        print(f"[Step 1 - Outer extrusion] Volume: {s1.Volume():.3f} expected ~{expected_vol1:.3f}")
        print(f"[Step 1 - Outer extrusion] Faces: {result.faces().size()} expected 6")
        print(f"[Step 1 - Outer extrusion] Cylindrical faces: {result.faces('%Cylinder').size()} expected 0")
        step1_ok = (
            abs(bb1.xlen - outer_size) < TOL and
            abs(bb1.zlen - outer_size) < TOL and
            abs(bb1.ylen - length_y) < TOL and
            abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-6
        )
        print(f"[Step 1 - Outer extrusion] {'PASS' if step1_ok else 'MISMATCH: outer prism not as expected'}")
    
        # --- Step 2: Inner square in XZ plane, centered, cut by extruding negatively along Y ---
        # Create a workplane on the +Y end face and cut back along -Y by length_y
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(inner_size, inner_size)
            .cutBlind(-length_y)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = (outer_size * outer_size - inner_size * inner_size) * length_y
        print("[Step 2 - Inner cut] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) "
              f"expected unchanged ~({outer_size:.3f}, {length_y:.3f}, {outer_size:.3f})")
        print(f"[Step 2 - Inner cut] Volume: {s2.Volume():.3f} expected ~{expected_vol2:.3f}")
        print(f"[Step 2 - Inner cut] Faces: {result.faces().size()} (expected 10 for a square tube)")
        print(f"[Step 2 - Inner cut] Planar faces: {result.faces('%Plane').size()} (should equal total faces)")
        print(f"[Step 2 - Inner cut] Cylindrical faces: {result.faces('%Cylinder').size()} expected 0")
        step2_ok = (
            abs(bb2.xlen - outer_size) < TOL and
            abs(bb2.zlen - outer_size) < TOL and
            abs(bb2.ylen - length_y) < TOL and
            abs(s2.Volume() - expected_vol2) / expected_vol2 < 1e-6 and
            result.faces("%Cylinder").size() == 0
        )
        print(f"[Step 2 - Inner cut] {'PASS' if step2_ok else 'MISMATCH: cut/volume/dims not as expected'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_size) < TOL, f"Overall X size: expected {outer_size}, got {bb.xlen}"
        assert abs(bb.zlen - outer_size) < TOL, f"Overall Z size: expected {outer_size}, got {bb.zlen}"
        assert abs(bb.ylen - length_y) < TOL, f"Overall Y length: expected {length_y}, got {bb.ylen}"
    
        # Single solid
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        # Volume check
        expected_vol = (outer_size * outer_size - inner_size * inner_size) * length_y
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Hollow verification via inside test:
        # center should be hollow, a point in the wall should be solid
        assert solid.isInside((0, 0, 0), tolerance=1e-6) is False, (
            "Center point (0,0,0) should be in the hollow region (not inside solid)"
        )
        wall_thickness = (outer_size - inner_size) / 2.0
        assert wall_thickness > 0, f"Wall thickness must be positive, got {wall_thickness}"
        assert solid.isInside((outer_size/2 - wall_thickness/2, 0, 0), tolerance=1e-6) is True, (
            "Point in the wall region should be inside solid"
        )
    
        # Face types: all planar
        assert final.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
        )
        assert final.faces("%Plane").size() == final.faces().size(), (
            f"All faces should be planar: planar={final.faces('%Plane').size()} total={final.faces().size()}"
        )
    
        # Deterministic face count for a rectangular tube made by a through square cut:
        # outer prism has 6 faces; cut adds 4 interior side faces -> total 10
        assert final.faces().size() == 10, f"Face count: expected 10, got {final.faces().size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00037494/gpt_generated.stl')
