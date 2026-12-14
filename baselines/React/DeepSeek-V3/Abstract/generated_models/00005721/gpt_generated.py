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
        # Define triangle points to create an obtuse scalene triangle
        # Using sides 5,7,9 which satisfies:
        # 5² + 7² < 9² (25 + 49 = 74 < 81) making it obtuse
        # All sides unequal makes it scalene
    
        # Calculate points to create the triangle
        # Place first point at origin, second along X axis
        p1 = (0, 0)
        p2 = (5, 0)
    
        # Calculate third point using law of cosines
        a, b, c = 5, 7, 9  # sides
        angle = math.acos((a*a + b*b - c*c)/(2*a*b))
        p3 = (b * math.cos(angle), b * math.sin(angle))
    
        # Create the triangle sketch
        triangle = (
            cq.Sketch()
            .segment(p1, p2)
            .segment(p2, p3)
            .segment(p3, p1)
            .assemble()  # convert to face
        )
    
        # Create 3D object with improvements
        result = (
            cq.Workplane("XY")
            .placeSketch(triangle)
            .extrude(3)  # increased thickness
            .faces(">Z").tag('top')  # tag top face
            .edges().fillet(0.5)  # fillet all edges
            .workplaneFromTagged('top')  # return to top face
            .center(2, 1)  # offset from center
            .hole(1)  # add a small hole
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00005721/gpt_generated.stl')
