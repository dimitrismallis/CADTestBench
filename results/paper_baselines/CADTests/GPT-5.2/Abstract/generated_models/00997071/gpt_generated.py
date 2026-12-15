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
        main_L = 80.0   # main rectangle length in X (long edge)
        main_W = 40.0   # main rectangle width in Y
        tab_L  = 20.0   # tab extension length in X
        tab_W  = 16.0   # tab width in Y
        thk    = 12.0   # extrusion thickness in Z
    
        hole_d = 30.0   # large center hole diameter
    
        # --- Step 1-2: Create a single 2D profile: main rectangle + two side tabs ---
        # Build all rectangles on the same workplane so they become a single face upon extrude.
        tab_dx = main_L / 2.0 + tab_L / 2.0
        profile = (
            cq.Workplane("XY")
            # main rectangle centered at origin
            .rect(main_L, main_W)
            # side tabs, each centered on midpoint of the long edge (left/right)
            .pushPoints([(-tab_dx, 0.0), (tab_dx, 0.0)])
            .rect(tab_L, tab_W)
        )
    
        # --- Step 3: Extrude the whole 2D profile to make the 3D body ---
        result = profile.extrude(thk)
    
        # --- Step 4: Cut a large circular through-hole at the center of the object ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions:
        exp_x = main_L + 2.0 * tab_L
        exp_y = main_W
        exp_z = thk
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Placement/origin checks (extrude goes from z=0..thk)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thk) < TOL, f"Z max: expected {thk}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole presence: one cylindrical face (through-hole wall)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (hole wall), got {cyl_faces}"
    
        # Hole circular edges: top and bottom circle
        circ_edges = result.edges("%CIRCLE").size()
        assert circ_edges == 2, f"Circular edges: expected 2 (hole rims), got {circ_edges}"
    
        # Must have exactly one top and one bottom face at extreme Z
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        # Volume check:
        area_profile = main_L * main_W + 2.0 * (tab_L * tab_W)
        vol_expected = area_profile * thk - (math.pi * (hole_d / 2.0) ** 2) * thk
        vol_actual = solid.Volume()
        assert abs(vol_actual - vol_expected) / vol_expected < 0.01, (
            f"Volume: expected ~{vol_expected:.3f}, got {vol_actual:.3f}"
        )
    
        # Symmetry checks via center of mass
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - thk/2.0) < 0.05, f"Center of mass Z: expected ~{thk/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997071/gpt_generated.stl')
