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
        # Create the shovel bucket with teeth
        bucket_profile = (
            cq.Workplane("XY")
            .moveTo(-25, 0)
            .threePointArc((0, 10), (25, 0))  # Curved top edge
            .lineTo(20, -15)  # Angled back edge
            .threePointArc((0, -20), (-20, -15))  # Curved bottom
            .close()
        )
    
        # Extrude and shell the bucket
        bucket = bucket_profile.extrude(8).faces(">Z").shell(2)
    
        # Add teeth to the bucket edge
        teeth = (
            cq.Workplane("XY")
            .workplane(offset=8)
            .rarray(10, 1, 5, 1, center=(0, -5, 0))
            .rect(4, 6)
            .extrude(-4)
        )
        bucket = bucket.cut(teeth)
    
        # Create simplified pivot joint mechanism
        joint = (
            cq.Workplane("XY")
            .workplane(offset=4)
            .transformed(offset=(0, -10, 0), rotate=(90, 0, 0))
            .cylinder(8, 6)  # Main joint cylinder
        )
    
        # Create pivot pin hole using proper planar face selection
        pin_hole = (
            cq.Workplane("XZ")
            .workplane(offset=-10)
            .center(0, 4)
            .circle(3)
            .extrude(16, both=True)
        )
        joint = joint.cut(pin_hole)
    
        # Create segmented arm
        lower_arm = (
            cq.Workplane("XY")
            .workplane(offset=4)
            .transformed(offset=(0, -10, 15), rotate=(90, 0, 0))
            .box(8, 40, 8)
            .faces(">Y")
            .workplane()
            .rect(10, 10)
            .extrude(30, taper=15)
        )
    
        upper_arm = (
            cq.Workplane("XY")
            .workplane(offset=4)
            .transformed(offset=(0, 20, 45), rotate=(90, 0, 0))
            .box(6, 30, 6)
        )
    
        # Create simplified hydraulic cylinder
        cylinder = (
            cq.Workplane("XY")
            .workplane(offset=4)
            .transformed(offset=(0, 0, 20), rotate=(90, 30, 0))
            .cylinder(25, 2)
        )
    
        # Combine all parts
        final_result = bucket.add(joint).add(lower_arm).add(upper_arm).add(cylinder)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00999374/gpt_generated.stl')
