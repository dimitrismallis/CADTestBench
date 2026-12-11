import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        side_len = 1.47802
        hex_height = 0.5
    
        cyl_d = 1.2
        cyl_r = cyl_d / 2.0
        cyl_height = 0.25  # must be half of hex_height
    
        TOL = 1e-3
    
        # --- Step 1: Hexagon (6 sides), side length = 1.47802, extrude to 0.5 (+Z from XY plane) ---
        # For a regular hexagon: side length s == circumradius R.
        # CadQuery polygon(nSides, diameter) uses circumcircle diameter, so diameter = 2*s.
        hex_diameter = 2.0 * side_len
    
        result = cq.Workplane("XY").polygon(6, hex_diameter).extrude(hex_height)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_hex_area = (3 * math.sqrt(3) / 2.0) * (side_len ** 2)
        expected_hex_vol = expected_hex_area * hex_height
        print("[Step 1 - Hex prism] BoundingBox (xmin,xmax,ymin,ymax,zmin,zmax): "
              f"({bb1.xmin:.5f},{bb1.xmax:.5f},{bb1.ymin:.5f},{bb1.ymax:.5f},{bb1.zmin:.5f},{bb1.zmax:.5f})")
        print("[Step 1 - Hex prism] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.5f}, {bb1.ylen:.5f}, {bb1.zlen:.5f})")
        print(f"[Step 1 - Hex prism] Expected z span: zmin=0.00000, zmax={hex_height:.5f}")
        print(f"[Step 1 - Hex prism] Volume: {vol1:.8f}")
        print(f"[Step 1 - Hex prism] Expected volume (analytic): {expected_hex_vol:.8f}")
        print(f"[Step 1 - Hex prism] Faces: {result.faces().size()} (expected: 8 => 6 side + top + bottom)")
        print(f"[Step 1 - Hex prism] PASS/MISMATCH: "
              f"{'PASS' if abs(bb1.zmin - 0.0) < TOL and abs(bb1.zmax - hex_height) < TOL and result.faces().size() == 8 else 'MISMATCH'}")
    
        # --- Step 2: Cylinder on top face, diameter 1.2, height 0.25 (half hex height) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_height, combine=True)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_cyl_vol = math.pi * (cyl_r ** 2) * cyl_height
        expected_total_vol = expected_hex_vol + expected_cyl_vol
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print("[Step 2 - Add cylinder] BoundingBox (xmin,xmax,ymin,ymax,zmin,zmax): "
              f"({bb2.xmin:.5f},{bb2.xmax:.5f},{bb2.ymin:.5f},{bb2.ymax:.5f},{bb2.zmin:.5f},{bb2.zmax:.5f})")
        print("[Step 2 - Add cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.5f}, {bb2.ylen:.5f}, {bb2.zlen:.5f})")
        print(f"[Step 2 - Add cylinder] Expected total z span: zmin=0.00000, zmax={(hex_height + cyl_height):.5f}")
        print(f"[Step 2 - Add cylinder] Volume: {vol2:.8f}")
        print(f"[Step 2 - Add cylinder] Expected volume (hex + cyl): {expected_total_vol:.8f}")
        print(f"[Step 2 - Add cylinder] Cylindrical faces: {cyl_faces} (expected: 1 curved outer face)")
        print(f"[Step 2 - Add cylinder] Total faces: {total_faces} (expected: typically 10 after fusion)")
        print(f"[Step 2 - Add cylinder] PASS/MISMATCH: "
              f"{'PASS' if abs(bb2.zmin - 0.0) < TOL and abs(bb2.zmax - (hex_height + cyl_height)) < TOL and cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions and placement (extruded upward from XY plane)
        assert abs(bb.zmin - 0.0) < TOL, (
            f"Overall zmin: expected 0.000000 (built from XY and extruded +Z), got {bb.zmin:.6f}"
        )
        assert abs(bb.zmax - (hex_height + cyl_height)) < TOL, (
            f"Overall zmax: expected {(hex_height + cyl_height):.6f}, got {bb.zmax:.6f}"
        )
        assert abs(bb.zlen - (hex_height + cyl_height)) < TOL, (
            f"Overall height (zlen): expected {(hex_height + cyl_height):.6f}, got {bb.zlen:.6f}"
        )
    
        # Cylinder height is half of hex height
        assert abs(cyl_height - (hex_height / 2.0)) < TOL, (
            f"Cylinder height: expected {hex_height/2.0:.6f} (half hex height), got {cyl_height:.6f}"
        )
    
        # Face/type checks
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (outer cylinder wall), got {result.faces('%Cylinder').size()}"
        )
        # After union, top planar region splits into cylinder top + surrounding annular-ish face, so 10 is typical.
        assert result.faces().size() == 10, (
            f"Total faces: expected 10 after fusing cylinder onto hex top, got {result.faces().size()}"
        )
    
        # Volume check (allow small relative tolerance)
        expected_total_vol = expected_hex_vol + expected_cyl_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.01, (
            f"Volume: expected {expected_total_vol:.8f}, got {actual_vol:.8f}, rel_err={rel_err:.6f}"
        )
    
        # Cylinder should start at z=hex_height and end at z=hex_height + cyl_height (since hex spans 0..hex_height)
        # Check a point inside the cylinder region is inside the solid:
        assert solid.isInside((0, 0, hex_height + cyl_height * 0.5), tolerance=1e-6), (
            "Containment: point inside cylinder region expected to be inside the solid, but isInside returned False"
        )
        # Check a point slightly above the cylinder top is outside:
        assert not solid.isInside((0, 0, hex_height + cyl_height + 0.01), tolerance=1e-6), (
            "Containment: point above cylinder top expected outside the solid, but isInside returned True"
        )
    
        # Symmetry: center of mass should lie on Z axis (x≈0,y≈0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, (
            f"Center of mass XY: expected (~0,~0), got ({com.x:.8f},{com.y:.8f})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00980651/gpt_generated.stl')
