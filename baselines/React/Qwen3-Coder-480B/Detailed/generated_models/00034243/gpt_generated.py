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
        main_diameter = 1.5
        main_height = 0.1
        hole_diameter = 0.1124
        padding = 0.041187
    
        # Calculate offset for holes
        main_radius = main_diameter / 2
        hole_radius = hole_diameter / 2
        offset_distance = main_radius/2 - hole_radius/2 - padding
    
        # Create main cylinder
        result = cq.Workplane("XY").circle(main_radius).extrude(main_height)
    
        # Create a workplane for the holes, rotated by 45 degrees
        # Place holes in a square pattern on this rotated workplane
        result = (
            result
            .faces(">Z")
            .workplane()
            .transformed(rotate=(0, 0, 45))
            .pushPoints([
                (offset_distance, offset_distance),
                (-offset_distance, offset_distance),
                (-offset_distance, -offset_distance),
                (offset_distance, -offset_distance)
            ])
            .hole(hole_diameter)
        )
    
        # Rotate 90 degrees around Y-axis
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00034243/gpt_generated.stl')
