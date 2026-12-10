# Python Modules

A module is a Python file that can be imported. `import package.module` binds the module name, while `from package.module import name` binds a selected object. Prefer absolute imports for clarity in larger projects.

The `if __name__ == "__main__"` guard lets a module expose functions when imported while still supporting direct execution.
