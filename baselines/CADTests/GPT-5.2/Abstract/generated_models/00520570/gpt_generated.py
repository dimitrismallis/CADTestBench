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
        # --- Parameters (mm) ---
        bottom_base = 60.0   # longer base
        top_base = 30.0      # shorter base
        trap_height = 25.0   # distance between bases
        thickness = 10.0     # extrusion thickness (Z)
    
        assert bottom_base > top_base > 0
        assert trap_height > 0
        assert thickness > 0
    
        # --- Step 1: Create 2D isosceles trapezoid profile on XY plane ---
        # Centered on X=0, bottom base at y=0, top base at y=trap_height
        xB = bottom_base / 2.0
        xT = top_base / 2.0
    
        pts = [
            (-xB, 0.0),
            ( xB, 0.0),
            ( xT, trap_height),
            (-xT, trap_height),
        ]
    
        # --- Step 2: Extrude to 3D then center in Z by translation ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)              # extrudes from z=0 to z=+thickness
            .translate((0, 0, -thickness/2)) # center about z=0
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - bottom_base) < TOL, f"X length: expected {bottom_base}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < TOL, f"Y length: expected {trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        # Ensure it spans y from 0 to height (profile built in that range)
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - trap_height) < TOL, f"Y max: expected {trap_height}, got {bb.ymax}"
    
        # Z should now be centered about 0
        assert abs(bb.zmin + thickness/2) < TOL, f"Z min: expected {-thickness/2}, got {bb.zmin}"
        assert abs(bb.zmax - thickness/2) < TOL, f"Z max: expected {thickness/2}, got {bb.zmax}"
    
        # Symmetry about X=0: center of mass x should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"Center of mass X: expected ~0.0, got {com.x}"
    
        # Face topology: extruded quadrilateral -> 6 planar faces
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check: volume = area(trapezoid) * thickness
        expected_area = 0.5 * (bottom_base + top_base) * trap_height
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Feature-specific: face at max Y corresponds to top base; its X span should be top_base
        top_face = result.faces(">Y").val()
        top_bb = top_face.BoundingBox()
        assert abs(top_bb.xlen - top_base) < TOL, f"Top base width: expected {top_base}, got {top_bb.xlen}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520570/gpt_generated.stl')
