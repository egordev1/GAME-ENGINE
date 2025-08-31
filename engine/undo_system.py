# engine/undo_system.py
from collections import deque

class Command:
    def execute(self):
        pass
        
    def undo(self):
        pass

class TransformCommand(Command):
    def __init__(self, obj, old_transform, new_transform):
        self.obj = obj
        self.old_transform = old_transform
        self.new_transform = new_transform
        
    def execute(self):
        transform = self.obj.get_component(Transform)
        if transform:
            transform.position = self.new_transform['position']
            transform.rotation = self.new_transform['rotation']
            transform.scale = self.new_transform['scale']
            
    def undo(self):
        transform = self.obj.get_component(Transform)
        if transform:
            transform.position = self.old_transform['position']
            transform.rotation = self.old_transform['rotation']
            transform.scale = self.old_transform['scale']

class UndoSystem:
    def __init__(self, max_history=100):
        self.undo_stack = deque(maxlen=max_history)
        self.redo_stack = deque(maxlen=max_history)
        
    def execute_command(self, command):
        command.execute()
        self.undo_stack.append(command)
        self.redo_stack.clear()
        
    def undo(self):
        if self.undo_stack:
            command = self.undo_stack.pop()
            command.undo()
            self.redo_stack.append(command)
            
    def redo(self):
        if self.redo_stack:
            command = self.redo_stack.pop()
            command.execute()
            self.undo_stack.append(command)
            
    def clear(self):
        self.undo_stack.clear()
        self.redo_stack.clear()