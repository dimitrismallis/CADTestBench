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
        # --- Parameters (units as given) ---
        base = 0.75
        height = 0.75
        thickness = 0.03
    
        # --- Step 1: Create right-triangle profile in the ZX plane ---
        # "XZ" workplane corresponds to the global ZX plane (normal is +Y).
        tri = (
            cq.Workplane("XZ")
            .moveTo(0, 0)             # (X=0, Z=0)
            .lineTo(base, 0)          # (X=base, Z=0)
            .lineTo(0, height)        # (X=0, Z=height)
            .close()
        )
    
        # --- Step 2: Extrude to thickness along the XZ plane normal (global +Y) ---
        prism = tri.extrude(thickness)
    
        # --- Step 3: Translate to center it along the Y-axis ---
        result = prism.translate((0, -thickness / 2.0, 0))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - base) < TOL, f"X size: expected {base}, got {bb.xlen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
        assert abs(bb.ylen - thickness) < TOL, f"Y size: expected {thickness}, got {bb.ylen}"
    
        # Placement in X and Z (triangle in +X,+Z quadrant)
        assert abs(bb.xmin - 0.0) < TOL, f"X min: expected 0, got {bb.xmin}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.xmax - base) < TOL, f"X max: expected {base}, got {bb.xmax}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Center along Y: symmetric about Y=0 after translation
        assert abs(bb.ymin + thickness / 2.0) < TOL, f"Y min: expected {-thickness/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - thickness / 2.0) < TOL, f"Y max: expected {thickness/2.0}, got {bb.ymax}"
        assert abs(solid.Center().y) < TOL, f"Solid center Y: expected 0, got {solid.Center().y}"
    
        # Topology: right-triangular prism => 5 faces
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 5, f"Faces: expected 5, got {result.faces().size()}"
    
        # Volume check
        expected_area = 0.5 * base * height
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00675092/gpt_generated.stl')
