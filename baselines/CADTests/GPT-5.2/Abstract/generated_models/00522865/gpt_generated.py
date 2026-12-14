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
        # --- Parameters (interpreting relative sizing from prompt) ---
        base_x = 80.0
        base_y = 50.0
        base_z = 8.0  # "slightly extrude"
    
        # Center pocket: half-size of original in X and Y
        pocket_x = base_x / 2.0
        pocket_y = base_y / 2.0
        pocket_depth = base_z / 2.0  # "hollow" (not thru), chosen as half thickness
    
        # Second pad: 3/4 size and 1/4 extrusion of original
        pad2_x = base_x * 0.75
        pad2_y = base_y * 0.75
        pad2_z = base_z * 0.25
    
        # Two tiny rectangles: very small bosses on top of 2nd pad
        tiny_x = base_x * 0.08
        tiny_y = base_y * 0.08
        tiny_z = base_z * 0.125  # small
    
        # Placement: either side of first symmetry line (X=0), slightly below second (Y=0)
        x_offset = pad2_x * 0.20
        y_offset = -pad2_y * 0.10  # "slightly below" -> negative Y
    
        # --- Step 1: Base rectangle, slightly extruded ---
        result = cq.Workplane("XY").rect(base_x, base_y).extrude(base_z)
    
        # --- Step 2: Centered rectangular hollow half size (pocket cut from top) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_x, pocket_y)
            .cutBlind(-pocket_depth)
        )
    
        # --- Step 3: On top center, minimally extruded rectangle (3/4 size, 1/4 height) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pad2_x, pad2_y)
            .extrude(pad2_z)
        )
    
        # --- Step 4: Two very tiny rectangles on top of second pad ---
        # Place on topmost face; symmetric in X about X=0, and below Y=0
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_offset, y_offset), (x_offset, y_offset)])
            .rect(tiny_x, tiny_y)
            .extrude(tiny_z)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        expected_xlen = base_x
        expected_ylen = base_y
        expected_zlen = base_z + pad2_z + tiny_z  # tiny bosses add max height
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Bounding box should be centered about X=0 and Y=0 (all features symmetric in X, centered in Y overall)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected ~0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"BB center Y: expected ~0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB min Z: expected 0, got {bb.zmin}"
    
        # Solid count (should be a single fused solid)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces sanity: at least top+bottom planar faces exist
        assert result.faces(">Z").size() >= 1, f"Top faces: expected >=1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() >= 1, f"Bottom faces: expected >=1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() >= 6, f"Planar faces: expected >=6, got {result.faces('%Plane').size()}"
    
        # Pocket verification by point containment:
        # Point in pocket void (near top, center) should be outside solid.
        z_in_pocket_void = base_z - pocket_depth / 2.0
        assert not solid.isInside((0, 0, z_in_pocket_void), tolerance=1e-6), (
            f"Pocket void containment: expected point (0,0,{z_in_pocket_void}) to be outside solid, but it is inside"
        )
        # Point under pocket (below pocket depth) should be inside solid.
        z_below_pocket = base_z - pocket_depth - 0.5
        assert solid.isInside((0, 0, z_below_pocket), tolerance=1e-6), (
            f"Pocket floor containment: expected point (0,0,{z_below_pocket}) to be inside solid, but it is outside"
        )
    
        # Second pad existence: point on its volume (but outside pocket area) should be inside solid above base
        z_in_pad2 = base_z + pad2_z / 2.0
        x_in_pad2_outside_pocket = (pocket_x / 2.0) + 2.0  # outside pocket in X
        assert solid.isInside((x_in_pad2_outside_pocket, 0, z_in_pad2), tolerance=1e-6), (
            f"Second pad containment: expected point to be inside solid, got outside"
        )
    
        # Tiny bosses: check two points near their centers at top layer are inside
        z_in_tiny = base_z + pad2_z + tiny_z / 2.0
        for sx in (-x_offset, x_offset):
            assert solid.isInside((sx, y_offset, z_in_tiny), tolerance=1e-6), (
                f"Tiny boss containment: expected inside at ({sx},{y_offset},{z_in_tiny}), got outside"
            )
        # Between tiny bosses at same Y and top layer should be outside (no connecting bar)
        assert not solid.isInside((0, y_offset, z_in_tiny), tolerance=1e-6), (
            f"Gap between tiny bosses: expected outside at (0,{y_offset},{z_in_tiny}), got inside"
        )
    
        # Volume check (analytic, within a few percent due to boolean kernel tolerances)
        base_vol = base_x * base_y * base_z
        pocket_vol = pocket_x * pocket_y * pocket_depth
        pad2_vol = pad2_x * pad2_y * pad2_z
        tiny_vol = 2.0 * tiny_x * tiny_y * tiny_z
        expected_vol = base_vol - pocket_vol + pad2_vol + tiny_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00522865/gpt_generated.stl')
