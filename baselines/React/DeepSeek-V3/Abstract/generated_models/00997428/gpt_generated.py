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
        # Main parameters
        bucket_height = 50
        top_diameter = 40
        bottom_diameter = 35
        wall_thickness = 3
        handle_diameter = 5
        handle_extension = 10
        fillet_radius = 2
    
        # Create main bucket with taper
        bucket = (
            cq.Workplane("XY")
            .circle(top_diameter/2)
            .workplane(offset=bucket_height)
            .circle(bottom_diameter/2)
            .loft()
        )
    
        # Create hollow interior with matching taper
        bucket = (
            bucket.faces(">Z").workplane()
            .circle((top_diameter/2) - wall_thickness)
            .workplane(offset=bucket_height-wall_thickness)
            .circle((bottom_diameter/2) - wall_thickness)
            .loft(combine="cut")
        )
    
        # Add fillets to top and bottom edges
        bucket = bucket.edges(">Z").fillet(fillet_radius)
        bucket = bucket.edges("<Z").fillet(fillet_radius)
    
        # Create curved handle using sweep
        handle_path = (
            cq.Workplane("XZ")
            .workplane(offset=top_diameter/2)
            .transformed(offset=(0, bucket_height*0.8, 0))
            .spline([(0,0), (15,5), (30,0), (15,-5), (0,0)])
        )
    
        handle = (
            cq.Workplane("YZ")
            .workplane(offset=15)
            .circle(handle_diameter/2)
            .sweep(handle_path, makeSolid=True)
        )
    
        # Combine bucket and handle
        final_result = bucket.union(handle)
    
        # Select all edges and fillet them (will automatically affect junction edges)
        final_result = final_result.edges().fillet(fillet_radius/2)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997428/gpt_generated.stl')
