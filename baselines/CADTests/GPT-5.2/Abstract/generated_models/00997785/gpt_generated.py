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
        # --- Parameters ---
        hex_flat_to_flat = 60.0
        hex_height = 20.0
    
        square_side = 30.0
        square_height = 15.0
        square_rotation_deg = 45.0
    
        # Derived
        hex_apothem = hex_flat_to_flat / 2.0
        hex_circumradius = hex_flat_to_flat / math.sqrt(3.0)  # R = 2a/sqrt(3)
        square_half_diag = (square_side * math.sqrt(2.0)) / 2.0
    
        # --- Step 1: Regular hexagon extruded to a prism ---
        result = cq.Workplane("XY").polygon(6, 2.0 * hex_circumradius).extrude(hex_height)
    
        # --- Step 2: Rotated square boss on top, centered, extruded upward ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(rotate=cq.Vector(0, 0, square_rotation_deg))
            .rect(square_side, square_side)
            .extrude(square_height)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Z extents
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (hex_height + square_height)) < TOL, (
            f"Z max: expected {hex_height + square_height}, got {bb.zmax}"
        )
        assert abs(bb.zlen - (hex_height + square_height)) < TOL, (
            f"Overall Z: expected {hex_height + square_height}, got {bb.zlen}"
        )
    
        # XY bbox dictated by hex orientation: X=2R, Y=2a (square is within apothem)
        expected_xlen = 2.0 * hex_circumradius
        expected_ylen = 2.0 * hex_apothem
        assert square_half_diag < hex_apothem + 1e-9, (
            f"Design constraint: expected square to fit within hex apothem; "
            f"need square_half_diag < hex_apothem. Got {square_half_diag:.3f} vs {hex_apothem:.3f}"
        )
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y: expected {expected_ylen}, got {bb.ylen}"
    
        # Volume check: hex prism + square prism
        hex_area = (3.0 * math.sqrt(3.0) / 2.0) * (hex_circumradius ** 2)
        square_area = square_side ** 2
        expected_vol = hex_area * hex_height + square_area * square_height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Vertical planar faces should be exactly 10 (6 hex sides + 4 square sides)
        vertical_planar = result.faces("%Plane and #Z").size()
        assert vertical_planar == 10, f"Vertical planar faces: expected 10, got {vertical_planar}"
    
        # Ensure there is at least one planar top face at z=hex_height+square_height (boss top)
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) >= 1, f"Top faces: expected >=1, got {len(top_faces)}"
        top_z = max(f.CenterOfBoundBox().z for f in top_faces)
        assert abs(top_z - (hex_height + square_height)) < TOL, (
            f"Top face Z: expected {hex_height + square_height}, got {top_z}"
        )
    
        # Ensure there is an exposed horizontal planar "step" face at z=hex_height (hex top around boss).
        # Use line intersection along +Z through a point that is inside the hex top but outside the square projection.
        # Choose point on +Y axis: y=hex_apothem*0.9 is inside hex (since |y|<apothem), and square doesn't reach that far (fits in apothem).
        probe_pt = (0.0, hex_apothem * 0.9, -1.0)
        faces_hit = solid.facesIntersectedByLine(probe_pt, (0, 0, 1))
        assert len(faces_hit) >= 2, f"Line intersection: expected >=2 faces hit, got {len(faces_hit)}"
        hit_zs = sorted([f.CenterOfBoundBox().z for f in faces_hit])
        # We expect intersections at bottom z~0 and top of hex z~hex_height, possibly also at very top depending on location.
        assert any(abs(z - hex_height) < 0.2 for z in hit_zs), (
            f"Step face at z={hex_height}: expected an intersection near {hex_height}, got hit zs {hit_zs}"
        )
    
        # Rotation check: square side faces should not be axis-aligned.
        # Count axis-aligned vertical planar faces; should be 4 from the hex only.
        aligned = 0
        for f in result.faces("%Plane and #Z").vals():
            n = f.normalAt()
            if abs(abs(n.x) - 1.0) < 1e-3 or abs(abs(n.y) - 1.0) < 1e-3:
                aligned += 1
        assert aligned == 4, f"Rotation check: expected 4 axis-aligned vertical faces (hex only), got {aligned}"
    
        # Center of mass on Z axis (symmetry) and expected Z value
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        expected_com_z = (
            (hex_area * hex_height) * (hex_height / 2.0)
            + (square_area * square_height) * (hex_height + square_height / 2.0)
        ) / expected_vol
        assert abs(com.z - expected_com_z) < 0.05, f"COM Z: expected {expected_com_z:.3f}, got {com.z:.3f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997785/gpt_generated.stl')
