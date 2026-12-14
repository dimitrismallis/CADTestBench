import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (mm)
        # -----------------------------
        block_side = 40.0
        block_height = 20.0
    
        hole_d = 16.0               # hole diameter in block (and pipe inner diameter)
        pipe_wall = 2.0             # radial wall thickness => outer diameter = hole_d + 2*pipe_wall
        pipe_od = hole_d + 2.0 * pipe_wall
    
        pipe_height = 18.0          # "almost the same amount as the square"
        assert pipe_height < block_height, "Design intent: pipe height should be slightly less than block height"
    
        # -----------------------------
        # Step 1: Square block (sketch square -> extrude)
        # -----------------------------
        result = cq.Workplane("XY").rect(block_side, block_side).extrude(block_height)
    
        # -----------------------------
        # Step 2: Hole in the top face (sketch circle -> negative extrusion / cut)
        # -----------------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(hole_d / 2.0)
            .extrude(-block_height, combine="cut")  # cut down through the block
        )
    
        # -----------------------------
        # Step 3: Annulus (pipe) on the top face (sketch two circles -> extrude up)
        # Inner circle matches hole diameter; outer circle slightly larger.
        # -----------------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(pipe_od / 2.0)
            .circle(hole_d / 2.0)   # nested circle makes annulus wire automatically
            .extrude(pipe_height)   # add pipe
        )
    
        # -----------------------------
        # --- Final object verification ---
        # -----------------------------
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: XY set by block, Z set by block + pipe
        expected_x = block_side
        expected_y = block_side
        expected_z = block_height + pipe_height
        assert abs(bb.xlen - expected_x) < TOL, f"BB X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"BB Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BB Z: expected {expected_z}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces:
        # - through-hole cylinder in block (1)
        # - pipe inner cylinder (1)
        # - pipe outer cylinder (1)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (hole + inner pipe + outer pipe), got {cyl_faces}"
    
        # Planar faces: deterministic here
        # - block: top, bottom, 4 sides = 6
        # - pipe: top ring face = 1, plus its inner & outer side faces are cylinders (already counted)
        # The block's original top face is split by the pipe footprint + hole, but still remains planar pieces.
        # Total planar faces should be 7: bottom (1) + 4 sides (4) + top annulus cap (1) + remaining exposed top of block (1 piece)
        # In practice, the exposed top of the block is one planar face (a square with an annular "step"/hole boundary).
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 7, f"Planar faces: expected 7, got {plane_faces}"
    
        # Volume check against analytic expectation:
        # block volume minus through-hole plus pipe ring volume.
        block_vol = block_side * block_side * block_height
        hole_vol = math.pi * (hole_d / 2.0) ** 2 * block_height
        pipe_vol = math.pi * ((pipe_od / 2.0) ** 2 - (hole_d / 2.0) ** 2) * pipe_height
        expected_vol = block_vol - hole_vol + pipe_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Centerline should be hollow all the way through entire Z extent.
        # Check that a point near the middle of the axis at various heights is NOT inside the solid.
        z_samples = [bb.zmin + 0.1, (bb.zmin + bb.zmax) / 2.0, bb.zmax - 0.1]
        for z in z_samples:
            inside = solid.isInside((0, 0, z), tolerance=1e-6)
            assert inside is False, f"Center axis should be hollow: expected isInside(False) at z={z:.3f}, got {inside}"
    
        # But a point in the pipe wall region should be inside at pipe height region
        # choose radius between inner and outer: r = hole_r + wall/2
        r_mid = (hole_d / 2.0) + pipe_wall / 2.0
        z_in_pipe = block_height + pipe_height / 2.0
        inside_wall = solid.isInside((r_mid, 0, z_in_pipe), tolerance=1e-6)
        assert inside_wall is True, (
            f"Pipe wall should exist: expected isInside(True) at (r={r_mid:.3f}, z={z_in_pipe:.3f}), got {inside_wall}"
        )
    
        # Sanity: block corner at mid-height should be inside material
        inside_block = solid.isInside((block_side / 2.0 - 0.5, block_side / 2.0 - 0.5, block_height / 2.0), tolerance=1e-6)
        assert inside_block is True, f"Block material check: expected True, got {inside_block}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681399/gpt_generated.stl')
