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
        height = 0.75
        outer_diameter = 0.533654
        wall_thickness = 0.017308
        small_hole_diameter = 0.090144
        small_hole_depth = 0.034616
        small_hole_wall_thickness = 0.005  # Adding wall thickness for the small hollow feature
    
        outer_radius = outer_diameter / 2
        inner_radius = outer_radius - wall_thickness
        small_hole_radius = small_hole_diameter / 2
    
        # Create main hollow cylinder
        cylinder = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutBlind(-height)
        )
    
        # Add bottom plate
        cylinder = cylinder.faces("<Z").workplane().circle(outer_radius).extrude(wall_thickness)
    
        # Create small hollow cylinder in center
        cylinder = (
            cylinder.faces("<Z")
            .workplane()
            .circle(small_hole_radius)
            .extrude(small_hole_depth)
            .faces(">Z")
            .workplane()
            .circle(small_hole_radius - small_hole_wall_thickness)
            .cutBlind(-small_hole_depth)
        )
    
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00522355/gpt_generated.stl')
