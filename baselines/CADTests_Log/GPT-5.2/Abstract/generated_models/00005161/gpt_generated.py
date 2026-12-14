import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R1 = 30.0   # radius of big cylinder
        H1 = 20.0   # height of big cylinder
    
        R2 = 25.0   # radius of second cylinder (slightly smaller)
        H2 = 35.0   # height of second cylinder (larger than H1)
    
        TOL = 1e-2
    
        # --- Step 1: Big cylinder (base at Z=0, centered on XY) ---
        big = cq.Workplane("XY").circle(R1).extrude(H1)
    
        # --- Debug: Step 1 ---
        bb1 = big.val().BoundingBox()
        vol1 = big.val().Volume()
        expected_vol1 = math.pi * (R1 ** 2) * H1
        print("[Step 1 - Big cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected approx ({2*R1:.2f}, {2*R1:.2f}, {H1:.2f})")
        print(f"[Step 1 - Big cylinder] zmin={bb1.zmin:.2f} expected 0.00, zmax={bb1.zmax:.2f} expected {H1:.2f}")
        print(f"[Step 1 - Big cylinder] Volume: {vol1:.2f} expected {expected_vol1:.2f}")
        print(f"[Step 1 - Big cylinder] Faces: {big.faces().size()} expected 3 (top, bottom, side)")
        print(f"[Step 1 - Big cylinder] Cylindrical faces: {big.faces('%Cylinder').size()} expected 1")
        ok1 = (abs(bb1.xlen - 2*R1) < TOL and abs(bb1.ylen - 2*R1) < TOL and abs(bb1.zlen - H1) < TOL
               and abs(bb1.zmin - 0.0) < TOL and big.faces('%Cylinder').size() == 1)
        print(f"[Step 1 - Big cylinder] {'PASS' if ok1 else 'MISMATCH: unexpected dimensions/topology'}")
    
        # --- Step 2: Second cylinder on top face, same center, unioned ---
        result = big.faces(">Z").workplane(centerOption="CenterOfMass").circle(R2).extrude(H2)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_total_vol = expected_vol1 + (math.pi * (R2 ** 2) * H2)
        print("[Step 2 - Add second cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) "
              f"expected approx ({2*R1:.2f}, {2*R1:.2f}, {H1+H2:.2f})")
        print(f"[Step 2 - Add second cylinder] zmin={bb2.zmin:.2f} expected 0.00, zmax={bb2.zmax:.2f} expected {H1+H2:.2f}")
        print(f"[Step 2 - Add second cylinder] Volume: {vol2:.2f} expected {expected_total_vol:.2f}")
        print(f"[Step 2 - Add second cylinder] Solids: {result.solids().size()} expected 1 (unioned)")
        print(f"[Step 2 - Add second cylinder] Faces: {result.faces().size()} expected 5 (2 planar bottoms/tops + 2 cylindrical sides + 1 annular step face)")
        print(f"[Step 2 - Add second cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} expected 2")
        ok2 = (abs(bb2.xlen - 2*R1) < TOL and abs(bb2.ylen - 2*R1) < TOL and abs(bb2.zlen - (H1+H2)) < TOL
               and abs(bb2.zmin - 0.0) < TOL and abs(bb2.zmax - (H1+H2)) < TOL
               and result.solids().size() == 1 and result.faces('%Cylinder').size() == 2)
        print(f"[Step 2 - Add second cylinder] {'PASS' if ok2 else 'MISMATCH: unexpected dimensions/topology'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - 2*R1) < TOL, f"Overall X size: expected {2*R1}, got {bb.xlen}"
        assert abs(bb.ylen - 2*R1) < TOL, f"Overall Y size: expected {2*R1}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (H1+H2)) < TOL, f"Overall zmax: expected {H1+H2}, got {bb.zmax}"
        assert abs(bb.zlen - (H1+H2)) < TOL, f"Overall Z size: expected {H1+H2}, got {bb.zlen}"
    
        # Topology checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 2, f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 3, f"Planar faces: expected 3 (bottom, top, shoulder), got {result.faces('%Plane').size()}"
        assert result.faces().size() == 5, f"Total faces: expected 5, got {result.faces().size()}"
    
        # Volume check (should be exact sum because union without overlap)
        expected_vol = expected_total_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Coaxial / centered sanity check via center of mass x,y ~ 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Centerline alignment: expected COM x,y ~ 0, got ({com.x}, {com.y})"
        assert 0.0 < com.z < (H1 + H2), f"COM z: expected between 0 and {H1+H2}, got {com.z}"
    
        # Ensure "second cylinder taller than first" and "slightly smaller diameter"
        assert H2 > H1, f"Height relation: expected H2>H1, got H2={H2}, H1={H1}"
        assert R2 < R1, f"Radius relation: expected R2<R1, got R2={R2}, R1={R1}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00005161/gpt_generated.stl')
