# utils/serializer.py
import json
from engine.components import Transform


class SceneSerializer:
    @staticmethod
    def save_scene(scene, filepath):
        data = {"objects": []}
        for obj in scene.objects:
            comp_data = []
            for comp in obj.components:
                if isinstance(comp, Transform):
                    comp_data.append({
                        "type": "Transform",
                        "data": {
                            "position": comp.position,
                            "rotation": comp.rotation,
                            "scale": comp.scale
                        }
                    })
                elif hasattr(comp, "__class__") and "Mesh" in comp.__class__.__name__:
                    comp_data.append({
                        "type": "MeshRenderer",
                        "data": {"mesh": comp.__class__.__name__}
                    })

            data["objects"].append({
                "name": obj.name,
                "components": comp_data
            })

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def load_scene(scene, filepath):
        from engine.components import GameObject, Transform, MeshRenderer, CubeMesh, SphereMesh

        mesh_map = {
            "CubeMesh": CubeMesh(),
            "SphereMesh": SphereMesh()
        }

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        scene.objects.clear()

        for obj_data in data["objects"]:
            obj = GameObject(obj_data["name"])
            for comp in obj_data["components"]:
                if comp["type"] == "Transform":
                    t = Transform(
                        pos=comp["data"]["position"],
                        rot=comp["data"]["rotation"],
                        scale=comp["data"]["scale"]
                    )
                    obj.add_component(t)
                elif comp["type"] == "MeshRenderer":
                    mesh = mesh_map.get(comp["data"]["mesh"])
                    if mesh:
                        obj.add_component(MeshRenderer(mesh))
            scene.add_object(obj)