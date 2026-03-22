class Category:
    def __init__(self, name, filters=None):
        if filters is None:
            filters = []
        self.name = name
        self.filters = filters