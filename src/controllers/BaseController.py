import os

class BaseController:

    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_dir = os.path.dirname(os.path.dirname(self.base_dir))
