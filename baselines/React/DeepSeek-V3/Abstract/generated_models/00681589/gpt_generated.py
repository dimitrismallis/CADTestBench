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
        # Create a 5-pointed star with slightly varied angles
        star = cq.Sketch()
    
        # Define star parameters
        outer_radius = 20
        inner_radius = 10
        points = 5
        angle_variation = math.radians(5)  # Convert to radians
    
        # Generate star points with slight angle variations
        star_points = []
        for i in range(points * 2):
            angle = i * (2 * math.pi / (points * 2)) + (angle_variation if i % 2 else 0)
            radius = inner_radius if i % 2 else outer_radius
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            star_points.append((x, y))
    
        # Create the star using polygon in Sketch API
        star.polygon(star_points)
    
        # Add fillets to the star points
        star.vertices().fillet(2)
    
        # Create base with star shape
        result = (cq.Workplane("XY")
                  .placeSketch(star)
                  .extrude(10, taper=15)  # Tapered extrusion for 3D effect
                  .faces(">Z")
                  .workplane()
                  .hole(5)  # Center hole
                 )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681589/gpt_generated.stl')
