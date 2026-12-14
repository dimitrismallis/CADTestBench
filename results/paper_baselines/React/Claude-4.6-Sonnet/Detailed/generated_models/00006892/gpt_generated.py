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
        # Dimensions
        length = 1.5
        width = 0.52105
        height = 0.15789
    
        # Semi-circle diameter and radius
        semi_diameter = 1.701232
        semi_radius = semi_diameter / 2  # 0.850616
    
        # Create the rectangular prism centered at origin
        prism = cq.Workplane("XY").box(length, width, height)
    
        # The semi-circle cuts through the center of one of the longer faces
        # Longer faces are the ones with length x height (at y = ±width/2)
        # We'll cut from the face at y = -width/2 (front face)
        # The semi-circle is in the XY plane, flat edge along y = -width/2
        # and curves inward (toward +Y)
    
        # Create the semi-circle cutter:
        # Center of the flat edge is at (0, -width/2, 0)
        # The semi-circle extends from y = -width/2 inward
        # We draw it on the XY plane
    
        # The semi-circle profile: flat edge along X axis at y = -width/2
        # Arc curves toward +Y (into the prism)
    
        y_face = -width / 2  # -0.260525
    
        # Create cutter as a 2D profile on XY plane, then extrude through height
        # Semi-circle centered at (0, y_face) with radius semi_radius
        # The flat chord is horizontal (along X), and the arc is above (in +Y direction)
    
        cutter = (
            cq.Workplane("XY")
            .moveTo(0, y_face)
            .circle(semi_radius)
            .extrude(height + 1, both=True)
        )
    
        # Actually, we need a semi-circle, not a full circle
        # Let's use a proper semi-circle profile
    
        # Semi-circle: flat edge at y = y_face, arc going into +Y
        # Points: left end (-semi_radius, y_face), right end (semi_radius, y_face)
        # Arc midpoint at (0, y_face + semi_radius)
    
        cutter = (
            cq.Workplane("XY")
            .moveTo(-semi_radius, y_face)
            .threePointArc((0, y_face + semi_radius), (semi_radius, y_face))
            .close()
            .extrude(height + 1, both=True)
        )
    
        # Cut the semi-circle from the prism
        result = prism.cut(cutter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00006892/gpt_generated.stl')
