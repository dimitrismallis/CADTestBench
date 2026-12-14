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
        # Parameters (units as given)
        L_main = 1.05
        W_main = 0.375
        H = 0.9
    
        # Side protrusions (rectangles sketched on side faces)
        L_tab = 0.6      # extrusion length outward from each side face
        W_tab = 0.15     # in-plane height along Y on the side face
        H_tab = H        # along Z on the side face
    
        # --- Step 1: Main rectangular prism (centered on XY) ---
        result = cq.Workplane("XY").box(L_main, W_main, H, centered=(True, True, False))
    
        # --- Step 2: Left side protrusion (on X-min face), extrude outward (-X) ---
        result = (
            result
            .faces("<X").workplane(centerOption="CenterOfMass")
            .rect(W_tab, H_tab)          # on YZ plane: width along Y, height along Z
            .extrude(L_tab)              # outward from face normal (-X)
        )
    
        # --- Step 3: Right side protrusion (on X-max face), extrude outward (+X) ---
        result = (
            result
            .faces(">X").workplane(centerOption="CenterOfMass")
            .rect(W_tab, H_tab)
            .extrude(L_tab)              # outward from face normal (+X)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        exp_x = L_main + 2 * L_tab
        exp_y = W_main
        exp_z = H
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y width: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z height: expected {exp_z}, got {bb.zlen}"
    
        # Placement: bottom at Z=0, centered in X and Y
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X center: expected 0.0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < TOL, f"Y center: expected 0.0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Volume check: main prism + 2 tabs (they only touch at faces, no overlap volume)
        vol_main = L_main * W_main * H
        vol_tab = L_tab * W_tab * H_tab
        exp_vol = vol_main + 2 * vol_tab
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-3, f"Volume: expected {exp_vol}, got {actual_vol}"
    
        # Topology sanity: all planar faces (no cylinders, etc.)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar, got planes={result.faces('%Plane').size()} of total={result.faces().size()}"
        )
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry: object should be symmetric about YZ plane and XZ plane => COM at (0,0,H/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"Center of mass X: expected 0.0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"Center of mass Y: expected 0.0, got {com.y}"
        assert abs(com.z - H / 2.0) < TOL, f"Center of mass Z: expected {H/2.0}, got {com.z}"
    
        # Feature presence: there should be two outermost side faces at extreme X (one each side)
        assert result.faces(">X").size() == 1, f"Faces at max X: expected 1, got {result.faces('>X').size()}"
        assert result.faces("<X").size() == 1, f"Faces at min X: expected 1, got {result.faces('<X').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520130/gpt_generated.stl')
