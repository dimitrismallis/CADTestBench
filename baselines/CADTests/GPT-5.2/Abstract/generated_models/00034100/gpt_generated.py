import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (mm)
        # -----------------------------
        L = 60.0   # overall length in X
        W = 30.0   # overall width in Y (shorter dimension)
        H = 12.0   # thickness in Z
    
        hole_d = 14.0
        hole_r = hole_d / 2.0
    
        # "circle positioned above the midpoint" -> shift along +Y from (0,0)
        hole_cy = 5.0
    
        # Wire-cutter-like slit: narrow straight slot from hole's top tangent to +Y edge
        slit_w = 1.2  # slit thickness (X direction)
    
        y_start = hole_cy + hole_r            # top tangent of hole
        y_edge = W / 2.0                      # +Y outer face location
        assert y_start < y_edge, "Chosen parameters must place hole sufficiently away from +Y edge to allow slit."
    
        span = y_edge - y_start               # desired Y span of slit (from start to edge)
        slit_len_rect = 2.0 * span            # because rect(height) is centered about its own center
    
        # -----------------------------
        # Step 1: Rectangular block (extruded rectangle)
        # -----------------------------
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # -----------------------------
        # Step 2: Circular hole above midpoint, cut through the block
        # -----------------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_cy)
            .circle(hole_r)
            .cutThruAll()
        )
    
        # -----------------------------
        # Step 3: Thin slit from hole top tangent to +Y edge, cut through
        # -----------------------------
        slit_yc = 0.5 * (y_start + y_edge)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, slit_yc)
            .rect(slit_w, slit_len_rect)
            .cutThruAll()
        )
    
        # -----------------------------
        # --- Final object verification ---
        # -----------------------------
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size should remain the original block dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Expect a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face-type sanity
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (hole), got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 6, f"Planar faces: expected >= 6, got {plane_faces}"
    
        # Volume check (block - cylinder - slit)
        block_vol = L * W * H
        hole_vol = math.pi * (hole_r ** 2) * H
        slit_vol = slit_w * span * H
        expected_vol = block_vol - hole_vol - slit_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} "
            f"(rel err {rel_err:.3%})"
        )
    
        # Center of mass: symmetry in X and Z, shift toward -Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 + TOL, f"COM X: expected ~0, got {com.x}"
        assert abs(com.z - H / 2.0) < 1e-6 + TOL, f"COM Z: expected ~{H/2.0}, got {com.z}"
        assert com.y < 0.0, f"COM Y: expected < 0 due to removed material at +Y, got {com.y}"
    
        # Slit opening at +Y edge near x=0 should be open
        probe_slit = (0.0, (W / 2.0) - 0.1, H / 2.0)
        assert not solid.isInside(probe_slit, tolerance=1e-6), (
            f"Slit opening: expected point {probe_slit} to be outside (in cut), but it is inside."
        )
    
        # Material exists near -Y edge
        probe_material = (0.0, (-W / 2.0) + 0.1, H / 2.0)
        assert solid.isInside(probe_material, tolerance=1e-6), (
            f"Base material: expected point {probe_material} to be inside, but it is outside."
        )
    
        # Ensure the slit does not extend below y_start *outside the hole* region:
        # choose x safely outside the circular hole (x > hole_r) but within the block.
        x_outside_hole = hole_r + 1.0
        probe_before_slit_outside_hole = (x_outside_hole, y_start - 0.2, H / 2.0)
        assert solid.isInside(probe_before_slit_outside_hole, tolerance=1e-6), (
            f"Slit start: expected point {probe_before_slit_outside_hole} to be inside "
            f"(outside hole and before slit begins), but it is outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00034100/gpt_generated.stl')
