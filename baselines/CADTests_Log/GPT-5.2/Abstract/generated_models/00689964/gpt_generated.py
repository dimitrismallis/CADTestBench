import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        head_af = 12.0          # hex head across-flats
        head_h = 5.0            # head height
        shank_d = 6.0           # shank diameter (smaller circle)
        shank_h = 20.0          # shank length extruded from top of head
    
        # Derived
        # CadQuery polygon(diameter=...) uses diameter across vertices (circumdiameter).
        # For a regular hex: across-flats AF = (sqrt(3)/2) * across-vertices Dv  => Dv = 2*AF/sqrt(3)
        hex_across_vertices = 2.0 * head_af / math.sqrt(3.0)
    
        # --- Step 1: Hex head (regular hexagon extruded) ---
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_across_vertices)  # regular hex, centered at origin
            .extrude(head_h)                  # extrude +Z
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        faces1 = result.faces().size()
        planar1 = result.faces("%Plane").size()
        cyl1 = result.faces("%Cylinder").size()
        expected_z1 = head_h
        print(f"[Step 1 - Hex head] BB (x,y,z)=({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) expected z={expected_z1:.3f}")
        print(f"[Step 1 - Hex head] Volume={vol1:.3f}")
        print(f"[Step 1 - Hex head] Faces total={faces1} planar={planar1} cyl={cyl1} (expected: planar only)")
        print(f"[Step 1 - Hex head] {'PASS' if abs(bb1.zlen-expected_z1)<1e-3 and cyl1==0 else 'MISMATCH: head dims/face types'}")
    
        # --- Step 2: Cylindrical shank extruded from top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(shank_d / 2.0)
            .extrude(shank_h)  # combine=True by default: fuse to head
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        faces2 = result.faces().size()
        planar2 = result.faces("%Plane").size()
        cyl2 = result.faces("%Cylinder").size()
        expected_z2 = head_h + shank_h
        print(f"[Step 2 - Add shank] BB (x,y,z)=({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) expected z={expected_z2:.3f}")
        print(f"[Step 2 - Add shank] Volume={vol2:.3f} (head + shank union)")
        print(f"[Step 2 - Add shank] Faces total={faces2} planar={planar2} cyl={cyl2} (expected: has cylindrical faces)")
        print(f"[Step 2 - Add shank] {'PASS' if abs(bb2.zlen-expected_z2)<1e-3 and cyl2>=1 else 'MISMATCH: overall height or missing cylinder'}")
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall height should be head_h + shank_h (since head starts at z=0 after extrude from XY plane)
        assert abs(bb.zlen - (head_h + shank_h)) < TOL, (
            f"Overall Z height: expected {head_h + shank_h}, got {bb.zlen}"
        )
    
        # Bottom should be at z=0 (extrude from XY plane defaults to starting at z=0)
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (head_h + shank_h)) < TOL, f"Top zmax: expected {head_h + shank_h}, got {bb.zmax}"
    
        # Shank diameter should control the max X/Y only if it's larger than head AF envelope (it isn't here).
        # We can at least assert the model is at least as wide as the shank.
        assert bb.xlen + TOL >= shank_d, f"Overall X width: expected >= {shank_d}, got {bb.xlen}"
        assert bb.ylen + TOL >= shank_d, f"Overall Y width: expected >= {shank_d}, got {bb.ylen}"
    
        # Face-type checks: should have cylindrical faces due to shank
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (shank), got {cyl_faces}"
    
        # Center of mass should be on Z axis (symmetry)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"COM XY: expected near (0,0), got ({com.x}, {com.y})"
    
        # Volume check (approx): head prism volume + shank cylinder volume
        # Hex area from AF: A = (sqrt(3)/2) * AF^2
        hex_area = (math.sqrt(3.0) / 2.0) * (head_af ** 2)
        head_vol_expected = hex_area * head_h
        shank_vol_expected = math.pi * (shank_d / 2.0) ** 2 * shank_h
        vol_expected = head_vol_expected + shank_vol_expected
        vol_actual = solid.Volume()
        # Allow some tolerance for kernel/units; should be very close though
        rel_err = abs(vol_actual - vol_expected) / vol_expected
        assert rel_err < 0.02, (
            f"Volume: expected ~{vol_expected:.3f}, got {vol_actual:.3f} (rel err {rel_err:.4f})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00689964/gpt_generated.stl')
