import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 0.5
        W = 0.5
        H = 0.633333
    
        cyl_h = 0.116667
        cyl_d = 0.316667
        cyl_r = cyl_d / 2.0
    
        cav_L = 0.411666
        cav_W = 0.411666
        cav_depth = 0.533333   # depth per prompt
        recess = 0.05          # cavity bottom recessed from outer bottom by 0.05
    
        # --- Step 1: Base rectangular block with base on Z=0 ---
        result = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # --- Step 2: Top cylinder centered on top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Step 3: Internal cavity from bottom, but recessed by 0.05 (does NOT open to bottom) ---
        # Create workplane on bottom face, offset upward by recess, then cut upward by cav_depth.
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass", offset=recess)
            .rect(cav_L, cav_W)
            .cutBlind(cav_depth)
        )
    
        # --- Step 4: Translate to ensure base sits on ground plane ---
        bb0 = result.val().BoundingBox()
        result = result.translate((0, 0, -bb0.zmin))
    
        # --- Final object verification ---
        TOL = 1e-3
        eps = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        exp_z = H + cyl_h
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Base alignment: expected zmin 0, got {bb.zmin}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylinder presence: one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (top cylinder), got {cyl_faces}"
    
        # Cavity z extents
        cav_z0 = recess
        cav_z1 = recess + cav_depth
        assert cav_z1 < H - 1e-6, f"Cavity top should be below block top: expected <{H}, got {cav_z1}"
    
        # Point containment checks:
        # Bottom material remains: center just above z=0 should be inside solid
        assert solid.isInside((0, 0, 0.0 + eps), tolerance=1e-7), (
            f"Bottom thickness: expected point (0,0,{eps}) inside solid, but it is outside"
        )
        # Inside cavity void region should be outside solid
        assert not solid.isInside((0, 0, cav_z0 + eps), tolerance=1e-7), (
            f"Cavity void: expected point (0,0,{cav_z0+eps}) outside solid, but it is inside"
        )
        assert not solid.isInside((0, 0, cav_z1 - eps), tolerance=1e-7), (
            f"Cavity void near top: expected point (0,0,{cav_z1-eps}) outside solid, but it is inside"
        )
        # Above cavity top but below block top should be inside again at center (since cavity doesn't reach top)
        assert solid.isInside((0, 0, cav_z1 + eps), tolerance=1e-7), (
            f"Above cavity top: expected point (0,0,{cav_z1+eps}) inside solid, but it is outside"
        )
    
        # Outside cavity footprint near corner should be solid throughout the block height (below top)
        px = L * 0.49
        py = W * 0.49
        assert solid.isInside((px, py, cav_z0 + eps), tolerance=1e-7), (
            f"Outside cavity: expected point ({px},{py},{cav_z0+eps}) inside solid, but it is outside"
        )
    
        # Volume check: block + cylinder - cavity
        block_vol = L * W * H
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        cav_vol = cav_L * cav_W * cav_depth
        expected_vol = block_vol + cyl_vol - cav_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520726/gpt_generated.stl')
