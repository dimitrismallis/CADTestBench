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
        # Parameters
        L = 1.10769
        W = 0.474725
        H = 0.18989
    
        cyl_diameter = L / 2  # ~0.553845
        cyl_radius = cyl_diameter / 2
        cyl_height = W  # 0.474725
    
        conn_diameter = cyl_diameter
        conn_radius = cyl_radius
        conn_height = cyl_height / 2  # ~0.237362
    
        inner_cyl_diameter = 0.194358
        inner_cyl_radius = inner_cyl_diameter / 2
    
        inner_box_size = inner_cyl_diameter  # 0.194358 x 0.194358
    
        # Base box centered at origin, extends from -H/2 to H/2 in Z
        # Actually let's build with base bottom at Z=0
        # Base box: centered in XY, bottom at Z=0
        base = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # Cylinder: positioned so it partially protrudes from the base
        # Center of cylinder in XY at (0, 0), bottom of cylinder at Z = H - some overlap
        # "partially protrudes" means it sits on top but overlaps slightly
        # Let's say cylinder bottom is at Z = H/2 (halfway through base top)
        # Actually, let's place cylinder center at Z = H + cyl_height/2 - overlap
        # Simple interpretation: cylinder bottom at Z = H - H/2 = H/2 (protrudes from base top)
        # Let's place it so bottom of cylinder is at Z=0 (same as base bottom), protruding upward
        # More natural: cylinder centered at X=0, Y=0, bottom at Z = H (on top of base)
        # "partially protrudes" - let's embed it slightly: bottom at Z = H - H/2
    
        cyl_bottom_z = H / 2  # partially inside base
        cyl_center_z = cyl_bottom_z + cyl_height / 2
    
        cylinder = cq.Workplane("XY").workplane(offset=cyl_bottom_z).circle(cyl_radius).extrude(cyl_height)
    
        # Connector box on top of cylinder
        conn_bottom_z = cyl_bottom_z + cyl_height
        connector = (cq.Workplane("XY")
                     .workplane(offset=conn_bottom_z)
                     .rect(conn_diameter, conn_diameter)
                     .extrude(conn_height))
    
        # Union base + cylinder + connector
        assembly = base.union(cylinder).union(connector)
    
        # Inner cylinder - cuts through center (full height of assembly)
        total_height = conn_bottom_z + conn_height
        inner_cyl = (cq.Workplane("XY")
                     .workplane(offset=-0.1)
                     .circle(inner_cyl_radius)
                     .extrude(total_height + 0.2))
    
        # Inner box - cuts through center
        inner_box = (cq.Workplane("XY")
                     .workplane(offset=-0.1)
                     .rect(inner_box_size, inner_box_size)
                     .extrude(total_height + 0.2))
    
        # Subtract inner cylinder and inner box
        assembly = assembly.cut(inner_cyl).cut(inner_box)
    
        # Arm: polyline defined by points in XZ plane (or XY?), extruded along width (Y direction)
        # Points: [(0, 0.316484), (-0.056, 0.483119), (L/2, 0.613244), (L/2, 0.434708)]
        # These look like (X, Z) coordinates
        # Extrude along Y (width direction)
        # The arm is a closed shape - we need to close it back to start
    
        arm_pts = [
            (0, 0.316484),
            (-0.056, 0.483119),
            (L/2, 0.613244),
            (L/2, 0.434708)
        ]
    
        # Create arm profile in XZ plane, extrude along Y
        arm = (cq.Workplane("XZ")
               .moveTo(arm_pts[0][0], arm_pts[0][1])
               .lineTo(arm_pts[1][0], arm_pts[1][1])
               .lineTo(arm_pts[2][0], arm_pts[2][1])
               .lineTo(arm_pts[3][0], arm_pts[3][1])
               .close()
               .extrude(W))
    
        # Union arm with assembly
        assembly = assembly.union(arm)
    
        # Rotate and translate to align
        # Rotate 90 degrees around X axis to align Z up properly
        # Then translate as needed
        # Based on typical mechanical part orientation, let's apply a rotation
        # The description says "rotate and translate to align and position it as required"
        # Let's rotate -90 degrees around X axis so the part faces forward
        assembly = assembly.rotate((0, 0, 0), (1, 0, 0), -90)
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520638/gpt_generated.stl')
