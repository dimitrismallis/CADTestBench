import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # Parameters
        side = 20.0          # square side length (mm)
        height = 200.0       # "extensive" extrusion height (mm)
        TOL = 1e-3
    
        # --- Step 1: Create square profile (as a pending wire) on XY ---
        wp = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        print("\n[Step 1 - Square profile]")
        print(f"[Step 1 - Square profile] Workplane stack size: {wp.size()} (expected: >=1 pending wire)")
        # Pending wire doesn't have volume/bbox as a solid; attempt to inspect safely
        # Using val() here should give a Wire (or Face depending on state); BoundingBox exists on Shape.
        shp1 = wp.val()
        bb1 = shp1.BoundingBox()
        print(f"[Step 1 - Square profile] Shape type: {type(shp1)}")
        print(f"[Step 1 - Square profile] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} (expected ~{side} x {side} x 0)")
        print(f"[Step 1 - Square profile] Faces selected: {wp.faces().size()} (expected: 0 at this stage)")
        print(
            f"[Step 1 - Square profile] "
            f"{'PASS' if abs(bb1.xlen - side) < 1e-6 and abs(bb1.ylen - side) < 1e-6 and bb1.zlen < 1e-6 else 'MISMATCH: profile bbox not square'}"
        )
    
        # --- Step 2: Extensive extrusion to create a tall prism ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        print("\n[Step 2 - Extrude]")
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = side * side * height
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} (expected {side} x {side} x {height})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f} (expected {expected_vol2:.3f})")
        print(f"[Step 2 - Extrude] Total faces: {result.faces().size()} (expected: 6 for a rectangular prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(
            f"[Step 2 - Extrude] "
            f"{'PASS' if (abs(bb2.xlen - side) < TOL and abs(bb2.ylen - side) < TOL and abs(bb2.zlen - height) < TOL) else 'MISMATCH: extruded dimensions incorrect'}"
        )
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall size
        assert abs(bb.xlen - side) < TOL, f"Overall X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
    
        # Positioning expectation: default extrude from XY plane goes +Z, base at z=0
        assert abs(bb.zmin - 0.0) < TOL, f"Base zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Top zmax: expected {height}, got {bb.zmax}"
    
        # Volume
        expected_vol = side * side * height
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face checks for a rectangular prism
        assert final.faces().size() == 6, f"Face count: expected 6, got {final.faces().size()}"
        assert final.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {final.faces('%Plane').size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Center of mass should be at (0,0,height/2) for a centered square extruded in +Z from z=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"Center of mass XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - height / 2.0) < TOL, f"Center of mass Z: expected {height/2.0}, got {com.z}"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00008835/gpt_generated.stl')
