import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters for the large cylinder
        large_radius = 20
        large_height = 20
    
        # Parameters for the small cylinder
        # Half the diameter means half the radius
        small_radius = large_radius / 2  # = 10
        # Five times the length
        small_height = large_height * 5  # = 100
    
        # Create the large cylinder centered at origin on XY plane
        # It extends from z = -large_height/2 to z = large_height/2
        large_cylinder = cq.Workplane("XY").cylinder(large_height, large_radius)
    
        # The bottom of the large cylinder is at z = -large_height/2 = -10
        # The small cylinder should be placed on the bottom, extending further downward
        # Small cylinder center will be at z = -large_height/2 - small_height/2
        small_cylinder_center_z = -large_height / 2 - small_height / 2
    
        small_cylinder = (
            cq.Workplane(cq.Plane(origin=(0, 0, small_cylinder_center_z), normal=(0, 0, 1)))
            .cylinder(small_height, small_radius)
        )
    
        # Combine both cylinders
        result = large_cylinder.union(small_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521217/gpt_generated.stl')
